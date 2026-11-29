import os
import uuid
import boto3
from dotenv import load_dotenv
from fastapi import HTTPException, UploadFile

load_dotenv()

ALLOWED_TYPES = {
    "image/jpeg": "jpeg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/bmp": "bmp",
    "image/webp": "webp",
    "image/heic": "heic",
}
ALLOWED_FOLDERS = {"artists", "albums", "tracks", "playlists", "users"}

S3_ENDPOINT_URL = (
    os.getenv("S3_ENDPOINT_URL") or os.getenv("AWS_ENDPOINT_URL_S3") or ""
).strip().rstrip("/")
S3_ACCESS_KEY_ID = (
    os.getenv("S3_ACCESS_KEY_ID") or os.getenv("AWS_ACCESS_KEY_ID") or ""
).strip()
S3_SECRET_ACCESS_KEY = (
    os.getenv("S3_SECRET_ACCESS_KEY") or os.getenv("AWS_SECRET_ACCESS_KEY") or ""
).strip()
S3_BUCKET_NAME = (
    os.getenv("S3_BUCKET_NAME") or os.getenv("AWS_S3_BUCKET") or "sharemusic-uploads"
).strip()
S3_REGION = (
    os.getenv("S3_REGION") or os.getenv("AWS_REGION") or "us-east-2"
).strip()
S3_PUBLIC_BASE_URL = (os.getenv("S3_PUBLIC_BASE_URL") or "").strip().rstrip("/")


def _get_s3_client():
    if not S3_ENDPOINT_URL or not S3_ACCESS_KEY_ID or not S3_SECRET_ACCESS_KEY:
        raise HTTPException(
            status_code=500,
            detail="Object storage credentials are not configured",
        )
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT_URL,
        aws_access_key_id=S3_ACCESS_KEY_ID,
        aws_secret_access_key=S3_SECRET_ACCESS_KEY,
        region_name=S3_REGION,
    )


def _build_public_url(object_key: str) -> str:
    if S3_PUBLIC_BASE_URL:
        return f"{S3_PUBLIC_BASE_URL}/{object_key}"
    return f"{S3_ENDPOINT_URL}/{S3_BUCKET_NAME}/{object_key}"


def _extract_object_key(image_url: str) -> str | None:
    if not image_url:
        return None
    if S3_PUBLIC_BASE_URL and image_url.startswith(f"{S3_PUBLIC_BASE_URL}/"):
        return image_url.removeprefix(f"{S3_PUBLIC_BASE_URL}/").lstrip("/")
    prefix = f"/{S3_BUCKET_NAME}/"
    if prefix in image_url:
        return image_url.split(prefix, 1)[1].lstrip("/")
    return None


def save_image(file: UploadFile, folder: str) -> str:
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(status_code=400, detail="Folder or model not allowed")

    extension = ALLOWED_TYPES.get(file.content_type)
    if not extension:
        raise HTTPException(status_code=415, detail="File extension not supported, DONKEY")

    file.file.seek(0)
    content = file.file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    object_key = f"{folder}/{folder}_{uuid.uuid4().hex}.{extension}"

    client = _get_s3_client()
    client.put_object(
        Bucket=S3_BUCKET_NAME,
        Key=object_key,
        Body=content,
        ContentType=file.content_type,
    )

    return _build_public_url(object_key)


def delete_image(image_url: str) -> bool:
    object_key = _extract_object_key(image_url)
    if not object_key:
        return False

    client = _get_s3_client()
    client.delete_object(Bucket=S3_BUCKET_NAME, Key=object_key)
    return True