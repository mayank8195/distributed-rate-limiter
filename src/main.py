import time
from fastapi import FastAPI, HTTPException, Header
from src.limiter import RateLimiter

app = FastAPI(title = "Distributed Rate Limiter Service")

# initialize the limiter
limiter = RateLimiter(rate = 0.2, capacity = 5)

@app.get("/")
def read_root():
    return{
        "status": "online",
        "message": "Distributed rate limiter is guarding this API"
    }
    
@app.get("/data")
def get_protected_data(user_id: str = Header(None)):
    """
    An endpoint that uses the 'user_id' from the HTTP Header
    to decide if the request should be allowed or not.
    """
    if not user_id:
        raise HTTPException(status_code = 400, detail = "Missing Header: user_id")

    # talk to java via the limiter logic
    if not limiter.is_allowed(user_id):
        raise HTTPException(
            status_code = 429,
            detail = "Too Many Requests. Your token bucket is empty!"
        ) 
    
    return{
        "user_id": user_id,
        "data": "This is highly sensitive data protected by Java-powered Mini-redis.",
        "timestamp": f"{time.time()}"
    }