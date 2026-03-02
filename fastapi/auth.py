from fastapi import APIRouter, Form, HTTPException, Header
from init_db import get_conn
from Databases.hashing import hash_password, verify_password
import uuid

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register")
def register(email: str = Form(...), password: str = Form(...), username: str = Form("")):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT id FROM users WHERE email=?", (email,))
    if c.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(password)
    c.execute(
        "INSERT INTO users (email, username, password, auth_provider) VALUES (?,?,?,?)",
        (email, username, hashed, "email")
    )
    user_id = c.lastrowid

    token = str(uuid.uuid4())
    c.execute("INSERT INTO user_sessions (token, user_id) VALUES (?,?)", (token, user_id))

    conn.commit()
    conn.close()
    return {"user_id": user_id, "token": token, "username": username, "email": email}


@router.post("/login")
def login(email: str = Form(...), password: str = Form(...)):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT id, username, password FROM users WHERE email=? AND auth_provider='email'", (email,))
    row = c.fetchone()

    if not row or not verify_password(password, row["password"]):
        conn.close()
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = str(uuid.uuid4())
    c.execute("INSERT INTO user_sessions (token, user_id) VALUES (?,?)", (token, row["id"]))
    conn.commit()
    conn.close()

    return {"user_id": row["id"], "token": token, "username": row["username"], "email": email}


@router.post("/google")
def google_auth(email: str = Form(...), firebase_uid: str = Form(...), username: str = Form("")):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT id, username FROM users WHERE firebase_uid=?", (firebase_uid,))
    row = c.fetchone()

    if row:
        user_id = row["id"]
        uname = row["username"]
    else:
        # Check if email exists with different provider
        c.execute("SELECT id FROM users WHERE email=? AND auth_provider='email'", (email,))
        existing = c.fetchone()
        if existing:
            # Link accounts
            c.execute("UPDATE users SET firebase_uid=?, auth_provider='google' WHERE id=?",
                      (firebase_uid, existing["id"]))
            user_id = existing["id"]
            uname = username
        else:
            c.execute(
                "INSERT INTO users (firebase_uid, email, username, auth_provider) VALUES (?,?,?,?)",
                (firebase_uid, email, username, "google")
            )
            user_id = c.lastrowid
            uname = username

    token = str(uuid.uuid4())
    c.execute("INSERT INTO user_sessions (token, user_id) VALUES (?,?)", (token, user_id))
    conn.commit()
    conn.close()

    return {"user_id": user_id, "token": token, "username": uname, "email": email}


@router.get("/me")
def get_me(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT u.id, u.email, u.username, u.address, u.auth_provider
        FROM user_sessions s JOIN users u ON s.user_id = u.id
        WHERE s.token=?
    """, (token,))
    row = c.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid token")
    return dict(row)
