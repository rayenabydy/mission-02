import hashlib
import json
import os

import redis
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()
cache = redis.Redis(host=os.getenv("REDIS_HOST", "redis"),
                    socket_connect_timeout=1, socket_timeout=1,
                    decode_responses=True)


class Ticket(BaseModel):
    description: str = Field(min_length=3, max_length=500)


def classify(text):
    text = text.lower()
    if any(w in text for w in ("server", "serveur", "down")):
        return {"category": "infrastructure", "priority": "high"}
    if any(w in text for w in ("wifi", "network", "reseau")):
        return {"category": "network", "priority": "high"}
    if any(w in text for w in ("login", "password")):
        return {"category": "authentication", "priority": "medium"}
    return {"category": "unknown", "priority": "low"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/classify")
def predict(ticket: Ticket):
    text = ticket.description.strip().lower()
    key = "v1:" + hashlib.sha256(text.encode()).hexdigest()
    try:
        value = cache.get(key)
        if value:
            return {**json.loads(value), "cache": "hit"}
    except redis.RedisError:
        pass
    result = classify(text)
    try:
        cache.setex(key, 120, json.dumps(result))
    except redis.RedisError:
        return {**result, "cache": "unavailable"}
    return {**result, "cache": "miss"}
