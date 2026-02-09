import random
from django.core.cache import cache

CODE_TTL = 60 * 5 


def generate_code() -> str:
    return str(random.randint(100000, 999999))


def save_confirmation_code(user_id: int, code: str):
    key = f"confirmation_code:{user_id}"
    cache.set(key, code, timeout=CODE_TTL)


def get_confirmation_code(user_id: int):
    key = f"confirmation_code:{user_id}"
    return cache.get(key)


def delete_confirmation_code(user_id: int):
    key = f"confirmation_code:{user_id}"
    cache.delete(key)
