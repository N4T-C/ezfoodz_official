from fastapi import APIRouter, HTTPException, Header, Body
from init_db import get_conn
from restaurant_auth import get_restaurant_from_token
import random
from pydantic import BaseModel
from typing import List

router = APIRouter(tags=["Orders"])


class OrderItem(BaseModel):
    item_id: int
    quantity: int


class PlaceOrderRequest(BaseModel):
    restaurant_id: int
    items: List[OrderItem]


def get_user_from_token(token: str):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT user_id FROM user_sessions WHERE token=?", (token,))
    row = c.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid token")
    return row["user_id"]


@router.post("/orders")
def place_order(order: PlaceOrderRequest, authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    user_id = get_user_from_token(token)

    conn = get_conn()
    c = conn.cursor()

    # Check restaurant is open
    c.execute("SELECT is_open FROM restaurants WHERE id=?", (order.restaurant_id,))
    rest = c.fetchone()
    if not rest:
        conn.close()
        raise HTTPException(status_code=404, detail="Restaurant not found")
    if not rest["is_open"]:
        conn.close()
        raise HTTPException(status_code=400, detail="Restaurant is currently closed")

    # Generate secret code
    secret_code = f"#{random.randint(1000, 9999)}"

    # Calculate total and validate items
    total = 0.0
    order_items_data = []
    for item in order.items:
        c.execute("SELECT id, name, price, is_available, restaurant_id FROM menu_items WHERE id=?", (item.item_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail=f"Item {item.item_id} not found")
        if row["restaurant_id"] != order.restaurant_id:
            conn.close()
            raise HTTPException(status_code=400, detail=f"Item {row['name']} does not belong to this restaurant")
        if not row["is_available"]:
            conn.close()
            raise HTTPException(status_code=400, detail=f"Item {row['name']} is currently unavailable")

        item_total = row["price"] * item.quantity
        total += item_total
        order_items_data.append((row["id"], row["name"], item.quantity, row["price"]))

    # Create order
    c.execute(
        "INSERT INTO orders (user_id, restaurant_id, secret_code, total) VALUES (?,?,?,?)",
        (user_id, order.restaurant_id, secret_code, total)
    )
    order_id = c.lastrowid

    # Insert order items
    for item_id, item_name, qty, price in order_items_data:
        c.execute(
            "INSERT INTO order_items (order_id, item_id, item_name, quantity, price) VALUES (?,?,?,?,?)",
            (order_id, item_id, item_name, qty, price)
        )

    conn.commit()
    conn.close()

    return {
        "order_id": order_id,
        "secret_code": secret_code,
        "total": total,
        "status": "preparing"
    }


@router.get("/orders/user/active")
def get_user_active_orders(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    user_id = get_user_from_token(token)

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT o.id, o.secret_code, o.status, o.total, o.created_at, o.restaurant_id,
               r.name as restaurant_name
        FROM orders o JOIN restaurants r ON o.restaurant_id = r.id
        WHERE o.user_id=? AND o.status != 'given'
        ORDER BY o.created_at DESC
    """, (user_id,))
    orders = []
    for row in c.fetchall():
        order = dict(row)
        c.execute("SELECT item_name, quantity, price FROM order_items WHERE order_id=?", (order["id"],))
        order["items"] = [dict(i) for i in c.fetchall()]
        orders.append(order)

    conn.close()
    return {"orders": orders}


@router.get("/orders/user/history")
def get_user_order_history(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    user_id = get_user_from_token(token)

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT o.id, o.secret_code, o.status, o.total, o.created_at, o.restaurant_id,
               r.name as restaurant_name
        FROM orders o JOIN restaurants r ON o.restaurant_id = r.id
        WHERE o.user_id=? AND o.status = 'given'
        ORDER BY o.created_at DESC
        LIMIT 50
    """, (user_id,))
    orders = []
    for row in c.fetchall():
        order = dict(row)
        c.execute("SELECT item_name, quantity, price FROM order_items WHERE order_id=?", (order["id"],))
        order["items"] = [dict(i) for i in c.fetchall()]
        orders.append(order)

    conn.close()
    return {"orders": orders}


@router.get("/orders/restaurant/{restaurant_id}")
def get_restaurant_orders(restaurant_id: int, authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)
    if rid != restaurant_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT o.id, o.secret_code, o.status, o.total, o.created_at, o.user_id
        FROM orders o
        WHERE o.restaurant_id=? AND o.status != 'given'
        ORDER BY o.created_at ASC
    """, (restaurant_id,))
    orders = []
    for row in c.fetchall():
        order = dict(row)
        c.execute("SELECT item_name, quantity, price FROM order_items WHERE order_id=?", (order["id"],))
        order["items"] = [dict(i) for i in c.fetchall()]
        orders.append(order)

    conn.close()
    return {"orders": orders}


@router.get("/orders/restaurant/{restaurant_id}/history")
def get_restaurant_order_history(restaurant_id: int, authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)
    if rid != restaurant_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT o.id, o.secret_code, o.status, o.total, o.created_at
        FROM orders o
        WHERE o.restaurant_id=? AND o.status = 'given'
        ORDER BY o.created_at DESC
        LIMIT 100
    """, (restaurant_id,))
    orders = []
    for row in c.fetchall():
        order = dict(row)
        c.execute("SELECT item_name, quantity, price FROM order_items WHERE order_id=?", (order["id"],))
        order["items"] = [dict(i) for i in c.fetchall()]
        orders.append(order)

    conn.close()
    return {"orders": orders}


@router.put("/orders/{order_id}/status")
def update_order_status(order_id: int, authorization: str = Header(...), status: str = Body(..., embed=True)):
    token = authorization.replace("Bearer ", "")

    valid_statuses = ["preparing", "ready", "given"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT restaurant_id, status as current_status FROM orders WHERE id=?", (order_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")

    rid = get_restaurant_from_token(token)
    if rid != row["restaurant_id"]:
        conn.close()
        raise HTTPException(status_code=403, detail="Not authorized")

    # Enforce status flow
    status_flow = {"preparing": "ready", "ready": "given"}
    current = row["current_status"]
    if current in status_flow and status != status_flow[current]:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Cannot change from '{current}' to '{status}'. Next status should be '{status_flow[current]}'")

    c.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()

    return {"status": status}
