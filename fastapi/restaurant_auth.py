from fastapi import APIRouter, Form, HTTPException, Header, UploadFile, File
from init_db import get_conn
from Databases.hashing import verify_password
import uuid
import os
import shutil

router = APIRouter(tags=["Restaurant Auth"])


@router.post("/restaurant/login")
def restaurant_login(email: str = Form(...), password: str = Form(...)):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT id, name, password FROM restaurants WHERE email=?", (email,))
    row = c.fetchone()

    if not row or not verify_password(password, row["password"]):
        conn.close()
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = str(uuid.uuid4())
    c.execute("INSERT INTO restaurant_sessions (token, restaurant_id) VALUES (?,?)", (token, row["id"]))
    conn.commit()
    conn.close()

    return {"token": token, "restaurant_id": row["id"], "name": row["name"]}


def get_restaurant_from_token(token: str):
    """Helper to validate restaurant session token and return restaurant_id."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT restaurant_id FROM restaurant_sessions WHERE token=?", (token,))
    row = c.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid session token")
    return row["restaurant_id"]


@router.get("/restaurant/me")
def restaurant_me(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    rid = get_restaurant_from_token(token)

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, name, description, cuisine_type, address, phone, image_path, is_open, rating FROM restaurants WHERE id=?", (rid,))
    row = c.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    return dict(row)
