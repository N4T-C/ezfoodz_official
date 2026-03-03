"""MongoDB connection and collection helpers for EZFOODZ."""
from motor.motor_asyncio import AsyncIOMotorClient
import certifi
import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb+srv://natc:N%40TCisRED2006X@ezfoodz.dli30u2.mongodb.net/?retryWrites=true&w=majority")
DB_NAME = os.getenv("MONGO_DB", "ezfoodz")

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB. Called on app startup."""
    global client, db
    client = AsyncIOMotorClient(MONGO_URL, tlsCAFile=certifi.where())
    db = client[DB_NAME]
    # Create indexes for fast lookups
    await db.users.create_index("email", unique=True)
    await db.users.create_index("firebase_uid", sparse=True)
    await db.restaurants.create_index("email", unique=True)
    await db.user_sessions.create_index("token", unique=True)
    await db.restaurant_sessions.create_index("token", unique=True)
    await db.orders.create_index("user_id")
    await db.orders.create_index("restaurant_id")
    print("✅ Connected to MongoDB Atlas")


async def close_db():
    """Close MongoDB connection. Called on app shutdown."""
    global client
    if client:
        client.close()
        print("🔌 MongoDB connection closed")


def get_db():
    """Get the database instance."""
    return db


async def get_next_id(collection_name: str) -> int:
    """Auto-increment integer ID for a collection (mimics SQLite AUTOINCREMENT)."""
    result = await db.counters.find_one_and_update(
        {"_id": collection_name},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True,
    )
    return result["seq"]
