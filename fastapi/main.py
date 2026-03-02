from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from init_db import init_db
from auth import router as auth_router
from restaurant_auth import router as restaurant_auth_router
from restaurants import router as restaurants_router
from menu_items import router as menu_items_router
from orders import router as orders_router
import os

app = FastAPI(title="EZFOODZ API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
os.makedirs("uploads", exist_ok=True)
os.makedirs("static/dashboard", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/dashboard", StaticFiles(directory="static/dashboard", html=True), name="dashboard")

# Include routers
app.include_router(auth_router)
app.include_router(restaurant_auth_router)
app.include_router(restaurants_router)
app.include_router(menu_items_router)
app.include_router(orders_router)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"status": "EZFOODZ backend running", "version": "2.0"}
