from fastapi import APIRouter, Form, HTTPException, Header
from init_db import get_conn
from restaurant_auth import get_restaurant_from_token

router = APIRouter(tags=["Menu Items"])


@router.get("/menu/{restaurant_id}")
def get_menu(restaurant_id: int, all: bool = False):
    """Get menu items for a restaurant. If all=False (default), only available items."""
    conn = get_conn()
    c = conn.cursor()

    if all:
        c.execute("SELECT id, name, category, cuisine, price, is_available FROM menu_items WHERE restaurant_id=?", (restaurant_id,))
    else:
        c.execute("SELECT id, name, category, cuisine, price, is_available FROM menu_items WHERE restaurant_id=? AND is_available=1", (restaurant_id,))

    rows = c.fetchall()
    conn.close()
    return {"items": [dict(r) for r in rows]}


@router.post("/menu/{restaurant_id}")
def add_item(
    restaurant_id: int,
    authorization: str = Header(...),
    name: str = Form(...),
    category: str = Form("veg"),
    cuisine: str = Form(""),
    price: float = Form(...)
):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)
    if rid != restaurant_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO menu_items (restaurant_id, name, category, cuisine, price) VALUES (?,?,?,?,?)",
        (restaurant_id, name, category, cuisine, price)
    )
    item_id = c.lastrowid
    conn.commit()
    conn.close()

    return {"id": item_id, "name": name, "category": category, "cuisine": cuisine, "price": price, "is_available": 1}


@router.put("/menu/item/{item_id}")
def edit_item(
    item_id: int,
    authorization: str = Header(...),
    name: str = Form(""),
    category: str = Form(""),
    cuisine: str = Form(""),
    price: float = Form(0)
):
    token = authorization.replace("Bearer ", "")
    conn = get_conn()
    c = conn.cursor()

    # Verify ownership
    c.execute("SELECT restaurant_id FROM menu_items WHERE id=?", (item_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")

    rid = get_restaurant_from_token(token)
    if rid != row["restaurant_id"]:
        conn.close()
        raise HTTPException(status_code=403, detail="Not authorized")

    updates = []
    values = []
    if name:
        updates.append("name=?")
        values.append(name)
    if category:
        updates.append("category=?")
        values.append(category)
    if cuisine:
        updates.append("cuisine=?")
        values.append(cuisine)
    if price > 0:
        updates.append("price=?")
        values.append(price)

    if updates:
        values.append(item_id)
        c.execute(f"UPDATE menu_items SET {', '.join(updates)} WHERE id=?", values)
        conn.commit()

    conn.close()
    return {"status": "updated"}


@router.delete("/menu/item/{item_id}")
def delete_item(item_id: int, authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT restaurant_id FROM menu_items WHERE id=?", (item_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")

    rid = get_restaurant_from_token(token)
    if rid != row["restaurant_id"]:
        conn.close()
        raise HTTPException(status_code=403, detail="Not authorized")

    c.execute("DELETE FROM menu_items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()

    return {"status": "deleted"}


@router.put("/menu/item/{item_id}/toggle")
def toggle_item(item_id: int, authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT restaurant_id, is_available FROM menu_items WHERE id=?", (item_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")

    rid = get_restaurant_from_token(token)
    if rid != row["restaurant_id"]:
        conn.close()
        raise HTTPException(status_code=403, detail="Not authorized")

    new_status = 0 if row["is_available"] else 1
    c.execute("UPDATE menu_items SET is_available=? WHERE id=?", (new_status, item_id))
    conn.commit()
    conn.close()

    return {"is_available": bool(new_status)}
