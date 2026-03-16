"""
Authentication package for JobTinder.
"""
from .utils import hash_password, verify_password
from .jwt_handler import create_access_token, verify_token, decode_access_token
from .service import AuthService
from .router import router, get_current_user, require_role

__all__ = [
    "hash_password",
    "verify_password",
    "create_access_token",
    "verify_token",
    "decode_access_token",
    "AuthService",
    "router",
    "get_current_user",
    "require_role"
]
