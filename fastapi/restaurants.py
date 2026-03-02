from fastapi import APIRouter, Form, HTTPException, Header, UploadFile, File, Query
from init_db import get_conn
from restaurant_auth import get_restaurant_from_token
import os
import shutil

router = APIRouter(tags=["Restaurants"])


@router.get("/restaurants")
def list_restaurants():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, name, description, cuisine_type, address, phone, image_path, is_open, rating FROM restaurants")
    rows = c.fetchall()
    conn.close()

    restaurants = []
    for r in rows:
        d = dict(r)
        if d["image_path"]:
            d["image_url"] = f"/uploads/{d['image_path']}"
        else:
            d["image_url"] = ""
        restaurants.append(d)

    return {"restaurants": restaurants}


@router.get("/restaurants/{restaurant_id}")
def get_restaurant(restaurant_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, name, description, cuisine_type, address, phone, image_path, is_open, rating FROM restaurants WHERE id=?", (restaurant_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    d = dict(row)
    d["image_url"] = f"/uploads/{d['image_path']}" if d["image_path"] else ""
    return d


@router.put("/restaurants/{restaurant_id}")
def update_restaurant(
    restaurant_id: int,
    authorization: str = Header(...),
    name: str = Form(""),
    description: str = Form(""),
    cuisine_type: str = Form(""),
    address: str = Form(""),
    phone: str = Form("")
):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)
    if rid != restaurant_id:
        raise HTTPException(status_code=403, detail="Not authorized for this restaurant")

    conn = get_conn()
    c = conn.cursor()

    # Only update fields that are provided
    updates = []
    values = []
    if name:
        updates.append("name=?")
        values.append(name)
    if description:
        updates.append("description=?")
        values.append(description)
    if cuisine_type:
        updates.append("cuisine_type=?")
        values.append(cuisine_type)
    if address:
        updates.append("address=?")
        values.append(address)
    if phone:
        updates.append("phone=?")
        values.append(phone)

    if updates:
        values.append(restaurant_id)
        c.execute(f"UPDATE restaurants SET {', '.join(updates)} WHERE id=?", values)
        conn.commit()

    conn.close()
    return {"status": "updated"}


@router.put("/restaurants/{restaurant_id}/toggle")
def toggle_restaurant(restaurant_id: int, authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)
    if rid != restaurant_id:
        raise HTTPException(status_code=403, detail="Not authorized for this restaurant")

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT is_open FROM restaurants WHERE id=?", (restaurant_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Restaurant not found")

    new_status = 0 if row["is_open"] else 1
    c.execute("UPDATE restaurants SET is_open=? WHERE id=?", (new_status, restaurant_id))
    conn.commit()
    conn.close()

    return {"is_open": bool(new_status)}


@router.post("/restaurants/{restaurant_id}/image")
async def upload_restaurant_image(
    restaurant_id: int,
    authorization: str = Header(...),
    file: UploadFile = File(...)
):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)
    if rid != restaurant_id:
        raise HTTPException(status_code=403, detail="Not authorized for this restaurant")

    os.makedirs("uploads", exist_ok=True)
    ext = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
    filename = f"restaurant_{restaurant_id}{ext}"
    filepath = os.path.join("uploads", filename)

    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)

    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE restaurants SET image_path=? WHERE id=?", (filename, restaurant_id))
    conn.commit()
    conn.close()

    return {"status": "uploaded", "image_url": f"/uploads/{filename}"}