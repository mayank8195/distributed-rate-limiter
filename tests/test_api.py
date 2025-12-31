from operator import truediv
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from src.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "online" in response.json()["status"]

def test_data_endpoint_no_header():
    # testing the 400 bad request case
    response = client.get("/data")
    assert response.status_code == 400
    assert response.json()["detail"] == "Missing Header: user_id"

@patch("src.main.limiter.is_allowed")
def test_data_endpoint_allowed(mock_is_allowed):
    # mock the limiter
    mock_is_allowed.return_cvalue = True

    headers = {"User-Id": "test_user"}
    response = client.get("/data", headers = headers)

    assert response.status_code == 200
    assert "protected by Java" in response.json()["data"]

@patch("src.main.limiter.is_allowed")
def test_data_endpoint_rate_limited(mock_is_allowed):
    # mock limiter to return false
    mock_is_allowed.return_value = False

    headers = {"User-ID": "test_user"}
    response = client.get("/data", headers = headers)
    
    assert response.status_code == 429
    assert "Too Many Requests" in response.json()["detail"]