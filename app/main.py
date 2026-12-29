from fastapi import BackgroundTasks
import asyncio
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from pydantic import BaseModel
from datetime import datetime, timedelta

app = FastAPI(
    title="CloudSync Enterprise Integration Platform",
    version="2.0"
)
SECRET_KEY = "cloudsync-demo-secret-change-before-production"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

orders = []

# Demo user
USERNAME = "admin"
PASSWORD = "admin123"


class Order(BaseModel):
    customer_name: str
    product: str
    amount: float


def create_access_token(data: dict):
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=30)

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        return username

    except JWTError:
        raise HTTPException(status_code=401, detail="Token expired or invalid")


@app.get("/")
def home():
    return {"message": "CloudSync Application Running"}


@app.get("/health")
def health():
    return {"status": "Healthy"}


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    if form_data.username != USERNAME or form_data.password != PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": form_data.username})

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@app.post("/orders")
def create_order(
    order: Order,
    username: str = Depends(verify_token)
):

    new_order = {
        "order_id": len(orders) + 1,
        "customer_name": order.customer_name,
        "product": order.product,
        "amount": order.amount,
        "status": "Received"
    }

    orders.append(new_order)

    return {
        "message": "Order integrated successfully",
        "created_by": username,
        "order": new_order
    }


@app.get("/orders")
def get_orders():
    return {
        "total_orders": len(orders),
        "orders": orders
    }


@app.get("/integration/status")
def integration_status():
    return {
        "api": "Running",
        "authentication": "JWT enabled",
        "integration": "Active"
    }


# Store integration processing results
integration_events = []


async def process_order_async(order_data: dict):

    await asyncio.sleep(5)

    integration_events.append({
        "order": order_data,
        "integration_status": "Processed",
        "message": "Order sent to external system"
    })


@app.post("/orders/async")
async def create_async_order(
    order: Order,
    background_tasks: BackgroundTasks,
    username: str = Depends(verify_token)
):

    order_data = {
        "order_id": len(orders) + 1,
        "customer_name": order.customer_name,
        "product": order.product,
        "amount": order.amount,
        "status": "Processing"
    }

    orders.append(order_data)

    background_tasks.add_task(
        process_order_async,
        order_data
    )

    return {
        "message": "Order accepted for asynchronous processing",
        "status": "Processing",
        "order": order_data
    }


@app.get("/integration/events")
def get_integration_events():

    return {
        "total_events": len(integration_events),
        "events": integration_events
    }
