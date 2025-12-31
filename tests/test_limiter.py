import pytest
from unittest.mock import MagicMock, patch
from src.limiter import RateLimiter

@pytest.fixture
def limiter():
    # initialize a limiter
    return RateLimiter(rate = 1.0, capacity = 2)

@patch("src.limiter.redis_client")
def test_first_request_allowed(mock_redis, limiter):
    # simulate a new user
    mock_redis.get.return_value = None

    assert limiter.is_allowed("test_user") is True
    # Ensure it tried to save the state to Redis
    assert mock_redis.set.call_count == 2

@patch("src.limiter.redis_client")
def test_rate_limiting_logic(mock_redis, limiter):
    # simulate a user with 0 tokens and an old ts
    # 1 sec has passed, so 1 token should be refilled
    mock_redis.get.side_effect = ["0", "1.0"]

    # mock time.time() to control the clock
    with patch("time.time", return_value = 2.0):
        # 2.0 (current) - 1,0 (last_ts) = 1.0 sec passed
        # 1.0 sec * 1.0 rate = 1 token refilled
        assert limiter.is_allowed("test_user") is True

@patch("src.limiter.redis_client")
def test_exhausted_bucket(mock_redis, limiter):
    # Simulate a user with 0 tokens and very little time passed
    mock_redis.get.side_effect = ["0", "1.9"]

    with patch("time.time", return_value = 2.0):
        # only 1.0 sec passed -> 0.1 token refilled -> total 0,1
        #  0.1 < 1.0 so should be false
        assert limiter.is_allowed("test_user") is False