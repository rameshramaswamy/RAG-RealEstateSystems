from slowapi import Limiter
from slowapi.util import get_remote_address
from app.core.config import settings

# Initialize limiter with the key function (IP address)
# In production, we can switch to limiting by User ID from JWT
limiter = Limiter(
    key_func=get_remote_address, 
    storage_uri=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}"
)