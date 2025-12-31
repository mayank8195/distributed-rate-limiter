import redis
from redis.connection import Connection
import os

# Config: Default to localhost:6379, but allow override via env vairables
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# Custom connection class that skips all initialization commands
class minimalRedisConnection(Connection):
    def on_connect(self):
        """Override to skip all initialization commands"""
        if self._parser is None:
            self._parser = self._parser_class(
                socket_read_size = self._socket_read_size
            )
        self._parser.on_connect(self) #setup to prevent the 'Nonetype' error

# create connecting poo; with health check disabled
pool = redis.ConnectionPool(
    host = REDIS_HOST,
    port = REDIS_PORT,
    decode_responses = True,
    socket_timeout = 5,
    connection_class = minimalRedisConnection,
    health_check_interval = 0 # disabling health checks that use unsupported commands
)

# The bridge:
redis_client = redis.Redis(connection_pool = pool)