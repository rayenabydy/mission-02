import pytest
from api.main import app, classify
from fastapi.testclient import TestClient


@pytest.mark.parametrize("text,expected", [
    ("server down", "infrastructure"),
    ("wifi impossible", "network"),
    ("login error", "authentication"),
    ("autre incident", "unknown"),
])
def test_classify(text, expected):
    assert classify(text)["category"] == expected


def test_health():
    assert TestClient(app).get("/health").status_code == 200


def test_invalid():
    assert TestClient(app).post("/classify", json={"description": ""}).status_code == 422
