from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    BackgroundTasks,
    UploadFile,
    File
)
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from pymongo import MongoClient
from dotenv import load_dotenv
from botocore.exceptions import ClientError, BotoCoreError
import boto3
import os
import asyncio
import uuid
from urllib.parse import quote

# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

S3_BUCKET_NAME = os.getenv(
    "S3_BUCKET_NAME",
    "cloudsync-skf-demo-179512357544-088dae74"
)

if not MONGODB_URL or not SECRET_KEY:
    raise RuntimeError(
        "MONGODB_URL or JWT_SECRET is missing"
    )

# --------------------------------------------------
# MONGODB CONNECTION
# --------------------------------------------------

client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=10000
)

database = client["cloudsync_db"]

orders_collection = database["orders"]
events_collection = database["integration_events"]

# --------------------------------------------------
# AWS S3 CONNECTION
# Uses EC2 IAM Role in AWS.
# No hardcoded AWS access keys.
# --------------------------------------------------

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION
)

S3_UPLOAD_PREFIX = "uploads/"

# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="CloudSync Enterprise Integration Platform",
    version="4.0",
    description="Enterprise Cloud and API Integration Platform"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# --------------------------------------------------
# DATA MODELS
# --------------------------------------------------

class Order(BaseModel):
    customer_name: str
    product: str
    amount: float


# --------------------------------------------------
# JWT AUTHENTICATION
# --------------------------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme)
):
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


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "CloudSync Application Running",
        "version": "4.0",
        "services": [
            "FastAPI",
            "MongoDB Atlas",
            "AWS S3",
            "JWT Authentication"
        ]
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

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


# --------------------------------------------------
# JWT TOKEN GENERATION
# --------------------------------------------------

@app.post("/token")
def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):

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
            "exp": datetime.now(timezone.utc)
            + timedelta(minutes=60)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# --------------------------------------------------
# CREATE ORDER
# --------------------------------------------------

@app.post("/orders")
def create_order(
    order: Order,
    current_user: str = Depends(get_current_user)
):

    order_data = order.model_dump()

    order_data["created_at"] = datetime.now(timezone.utc)
    order_data["created_by"] = current_user

    result = orders_collection.insert_one(order_data)

    order_data["_id"] = str(result.inserted_id)

    return {
        "message": "Order saved successfully",
        "order_id": str(result.inserted_id),
        "order": order_data
    }


# --------------------------------------------------
# RETRIEVE ORDERS
# --------------------------------------------------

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


# --------------------------------------------------
# BACKGROUND ORDER PROCESSING
# --------------------------------------------------

async def process_order(order_data: dict):

    await asyncio.sleep(5)

    event = {
        "event": "Order processed",
        "customer_name": order_data["customer_name"],
        "product": order_data["product"],
        "timestamp": datetime.now(timezone.utc)
    }

    events_collection.insert_one(event)


# --------------------------------------------------
# ASYNCHRONOUS ORDER
# --------------------------------------------------

@app.post("/orders/async")
async def create_async_order(
    order: Order,
    background_tasks: BackgroundTasks,
    current_user: str = Depends(get_current_user)
):

    order_data = order.model_dump()

    order_data["created_at"] = datetime.now(timezone.utc)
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


# --------------------------------------------------
# INTEGRATION EVENTS
# --------------------------------------------------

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


# --------------------------------------------------
# INTEGRATION STATUS
# --------------------------------------------------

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


# ==================================================
# AWS S3 INTEGRATION
# ==================================================


# --------------------------------------------------
# UPLOAD FILE TO S3
# --------------------------------------------------

@app.post("/s3/upload")
def upload_file(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    safe_filename = os.path.basename(file.filename)

    object_key = (
        S3_UPLOAD_PREFIX
        + str(uuid.uuid4())
        + "-"
        + safe_filename
    )

    try:

        s3_client.upload_fileobj(
            file.file,
            S3_BUCKET_NAME,
            object_key,
            ExtraArgs={
                "ContentType": file.content_type
                or "application/octet-stream"
            }
        )

        return {
            "message": "File uploaded successfully",
            "bucket": S3_BUCKET_NAME,
            "file_name": safe_filename,
            "object_key": object_key,
            "uploaded_by": current_user
        }

    except (ClientError, BotoCoreError) as error:

        raise HTTPException(
            status_code=502,
            detail=f"S3 upload failed: {str(error)}"
        )

    finally:
        file.file.close()


# --------------------------------------------------
# LIST FILES FROM S3
# --------------------------------------------------

@app.get("/s3/files")
def list_s3_files(
    current_user: str = Depends(get_current_user)
):

    try:

        response = s3_client.list_objects_v2(
            Bucket=S3_BUCKET_NAME,
            Prefix=S3_UPLOAD_PREFIX
        )

        files = []

        for item in response.get("Contents", []):

            files.append({
                "file_name": item["Key"].split("/", 1)[-1],
                "object_key": item["Key"],
                "size_bytes": item["Size"],
                "last_modified": item["LastModified"].isoformat()
            })

        return {
            "bucket": S3_BUCKET_NAME,
            "total_files": len(files),
            "files": files
        }

    except (ClientError, BotoCoreError) as error:

        raise HTTPException(
            status_code=502,
            detail=f"S3 listing failed: {str(error)}"
        )


# --------------------------------------------------
# DOWNLOAD FILE FROM S3
# --------------------------------------------------

@app.get("/s3/download/{object_key:path}")
def download_s3_file(
    object_key: str,
    current_user: str = Depends(get_current_user)
):

    if not object_key.startswith(S3_UPLOAD_PREFIX):
        raise HTTPException(
            status_code=400,
            detail="Invalid S3 object key"
        )

    try:

        response = s3_client.get_object(
            Bucket=S3_BUCKET_NAME,
            Key=object_key
        )

        filename = object_key.split("/")[-1]

        return StreamingResponse(
            response["Body"].iter_chunks(),
            media_type=response.get(
                "ContentType",
                "application/octet-stream"
            ),
            headers={
                "Content-Disposition":
                f"attachment; filename*=UTF-8''{quote(filename)}"
            }
        )

    except ClientError as error:

        code = error.response.get(
            "Error", {}
        ).get("Code")

        if code in ["NoSuchKey", "404"]:
            raise HTTPException(
                status_code=404,
                detail="File not found in S3"
            )

        raise HTTPException(
            status_code=502,
            detail="S3 download failed"
        )


# --------------------------------------------------
# DELETE FILE FROM S3
# --------------------------------------------------

@app.delete("/s3/files/{object_key:path}")
def delete_s3_file(
    object_key: str,
    current_user: str = Depends(get_current_user)
):

    if not object_key.startswith(S3_UPLOAD_PREFIX):
        raise HTTPException(
            status_code=400,
            detail="Invalid S3 object key"
        )

    try:

        s3_client.delete_object(
            Bucket=S3_BUCKET_NAME,
            Key=object_key
        )

        return {
            "message": "File deleted successfully",
            "object_key": object_key,
            "deleted_by": current_user
        }

    except (ClientError, BotoCoreError):

        raise HTTPException(
            status_code=502,
            detail="S3 deletion failed"
        )
