from src.limiter import RateLimiter
import time

rl = RateLimiter(rate=0.5, capacity=2) # 1 token every 2 seconds
for i in range(5):
    print(f"Attempt {i+1}: {rl.is_allowed('user123')}")
    time.sleep(1)