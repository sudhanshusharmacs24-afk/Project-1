import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "sudhanshu_dsa")

client: AsyncIOMotorClient | None = None
database = None


async def connect_to_mongo():
    """Initialize MongoDB connection on app startup."""
    global client, database
    client = AsyncIOMotorClient(MONGODB_URL)
    database = client[DATABASE_NAME]
    print(f"Connected to MongoDB at {MONGODB_URL}, database: {DATABASE_NAME}")


async def close_mongo_connection():
    """Close MongoDB connection on app shutdown."""
    global client
    if client:
        client.close()
        print("MongoDB connection closed")


def get_database():
    return database
