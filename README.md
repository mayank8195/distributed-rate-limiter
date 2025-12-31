# Distributed Rate Limiter: Polyglot System (Java + Python)

A high-performance, distributed rate-limiting service that demonstrates inter-process communication between a **custom Java Redis clone** and a **Python FastAPI gateway**. This project showcases how to synchronize user state across multiple API nodes using the Token Bucket algorithm.

## Key Features

* **Polyglot Interoperability:** Seamless communication between a Java storage backend and a Python logic layer using the RESP protocol.
* **Token Bucket Algorithm:** Implements "Lazy Refilling" to calculate token availability on-the-fly, reducing background processing overhead.
* **Custom RESP Handler:** Features a specialized Python Redis connection class designed to work with minimal, custom-built Redis implementations.
* **Standardized Status Codes:** Enforces `HTTP 429 Too Many Requests` when limits are exceeded, following industry best practices.
* **Mock-Based Testing:** 100% test coverage using mocks to verify algorithmic integrity independently of the storage backend.

---

## Architecture & Design

### 1. Storage Layer (Java Mini-Redis)

The "Source of Truth." It provides the shared memory for user tokens and timestamps. By using a custom Java implementation, the system maintains strict control over memory management and persistence via an **Append-Only File (AOF)**.

### 2. Logic Layer (Python FastAPI)

The "Gatekeeper." It intercepts incoming HTTP requests, extracts the `User-Id` from headers, and performs the rate-limiting math. Because this layer is stateless, you can spin up multiple instances to handle millions of requests while relying on the Java backend for synchronization.

### 3. The Lazy Refill Math

Instead of a worker thread constantly adding tokens, the system calculates the "drift" since the last request:

* $Tokens_{added} = (Current_{time} - Last_{update}) \times Rate$
* $New_{balance} = \min(Capacity, Previous_{tokens} + Tokens_{added})$

---

## Getting Started

### Prerequisites

* Java 17+ and Maven (for the Storage Layer)
* Python 3.10+ (for the Logic Layer)
* Virtual Environment (venv)

### Installation & Running

1. **Start the Java Storage Backend:**

```bash
git clone https://github.com/mayank8195/mini-redis.git
cd mini-redis

# In the java-redis directory
mvn clean compile exec:java -Dexec.mainClass="com.miniredis.network.RedisServer"

```

2. **Setup the Python Logic Layer:**

```bash
# In the distributed-rate-limiter directory
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

```

3. **Start the API Gateway:**

```bash
uvicorn src.main:app --reload

```

---

## Testing

### Automated Test Suite

The project utilizes `pytest` to verify both the mathematical logic of the limiter and the HTTP responses of the API.

* **Unit Tests:** Validate that tokens refill at the correct rate.
* **Integration Tests:** Ensure that missing headers return `400 Bad Request` and exhausted buckets return `429 Too Many Requests`.

Run all tests:

```bash
.venv/bin/pytest

```

### Manual Verification

You can observe the rate limiter in action by sending burst requests via `curl`:

```bash
# First 5 requests succeed (Burst Capacity)
# 6th request returns 429
curl -v -H "User-Id: name" http://127.0.0.1:8000/data

```

---

## Future Roadmap

* **Sliding Window Log:** Implement a more precise (though memory-intensive) sliding window algorithm for strict compliance requirements.
* **Redis Lua Scripting:** Move the "Read-Calculate-Write" logic into a Lua script on the Java side to ensure atomicity under extreme concurrency.
* **Dashboard:** A real-time monitoring frontend to visualize bucket levels and rejection rates per user.

---
