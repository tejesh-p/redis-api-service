import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import redis
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
API_KEY = os.getenv("API_KEY", "")
r = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=True)


def check_auth(x_api_key: str = Header(default=None)):
    if not x_api_key or x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")


class SetBody(BaseModel):
    key: str
    value: str


class SetexBody(BaseModel):
    key: str
    value: str
    ttl: int


@app.get("/get/{key}")
def get_key(key: str, x_api_key: str = Header(default=None)):
    check_auth(x_api_key)
    value = r.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found")
    return {"key": key, "value": value}


@app.post("/set")
def set_key(body: SetBody, x_api_key: str = Header(default=None)):
    check_auth(x_api_key)
    r.set(body.key, body.value)
    return {"ok": True}


@app.post("/setex")
def setex_key(body: SetexBody, x_api_key: str = Header(default=None)):
    check_auth(x_api_key)
    r.setex(body.key, body.ttl, body.value)
    return {"ok": True}
