# This re-exports extensions from app/__init__.py for easier imports
from app import db, jwt, limiter

__all__ = ['db', 'jwt', 'limiter']