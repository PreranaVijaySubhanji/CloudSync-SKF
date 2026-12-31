from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from jose import jwt, JWTError
from datetime import datetime, timedelta
from pymongo import MongoClient
from dotenv import load_dotenv
from bson import ObjectId
import os
import asyncio

# Load environment variables
load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"

if not MONGODB_URL or not SECRET_KEY:
    raise RuntimeError("MONGODB_URL or JWT_SECRET is missing from .env")

# MongoDB connection
client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=10000
)

database = client["cloudsync_db"]

orders_collection = database["orders"]
events_collection = database["integration_events"]

# FastAPI application
app = FastAPI(
    title="CloudSync Enterprise Integration Platform",
    version="3.0"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# Order model
class Order(BaseModel):
    customer_name: str
    product: str
    amount: float


# Authentication
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username != "admin":
            raise HTTPException(
                status_code=401,
                detail="Invalid user"
            )

        return username

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "CloudSync Application Running"
    }


# Health check
@app.get("/health")
def health():
    try:
        client.admin.command("ping")

        return {
            "status": "Healthy",
            "mongodb": "Connected"
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"MongoDB connection failed: {str(error)}"
        )


# Login and JWT token generation
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    if (
        form_data.username != "admin"
        or form_data.password != "admin123"
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password"
        )

    token = jwt.encode(
        {
            "sub": form_data.username,
            "exp": datetime.utcnow() + timedelta(minutes=60)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Create and save an order
@app.post("/orders")
def create_order(
    order: Order,
    current_user: str = Depends(get_current_user)
):
    order_data = order.model_dump()
    order_data["created_at"] = datetime.utcnow()
    order_data["created_by"] = current_user

    result = orders_collection.insert_one(order_data)

    # Convert MongoDB ObjectId to a string
    order_data["_id"] = str(result.inserted_id)

    return {
        "message": "Order saved successfully",
        "order_id": str(result.inserted_id),
        "order": order_data
    }

# Retrieve all orders
@app.get("/orders")
def get_orders(
    current_user: str = Depends(get_current_user)
):

    orders = list(orders_collection.find())

    for order in orders:
        order["_id"] = str(order["_id"])

    return {
        "total_orders": len(orders),
        "orders": orders
    }


# Background order processing
async def process_order(order_data: dict):

    await asyncio.sleep(5)

    event = {
        "event": "Order processed",
        "customer_name": order_data["customer_name"],
        "product": order_data["product"],
        "timestamp": datetime.utcnow()
    }

    events_collection.insert_one(event)


# Create an asynchronous order
@app.post("/orders/async")
async def create_async_order(
    order: Order,
    background_tasks: BackgroundTasks,
    current_user: str = Depends(get_current_user)
):

    order_data = order.model_dump()

    order_data["created_at"] = datetime.utcnow()
    order_data["created_by"] = current_user
    order_data["processing_status"] = "Accepted"

    result = orders_collection.insert_one(order_data)

    background_tasks.add_task(
        process_order,
        order_data
    )

    return {
        "message": "Order accepted for background processing",
        "order_id": str(result.inserted_id),
        "status": "Accepted"
    }


# Retrieve integration events
@app.get("/integration/events")
def get_events(
    current_user: str = Depends(get_current_user)
):

    events = list(events_collection.find())

    for event in events:
        event["_id"] = str(event["_id"])

    return {
        "total_events": len(events),
        "events": events
    }


# Integration status
@app.get("/integration/status")
def integration_status():

    try:
        client.admin.command("ping")

        return {
            "application": "CloudSync",
            "database": "MongoDB Atlas",
            "status": "Connected"
        }

    except Exception:
        return {
            "application": "CloudSync",
            "database": "MongoDB Atlas",
            "status": "Disconnected"
        }