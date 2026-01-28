"""
Server entry point that imports the FastAPI app from main module.
This file is used by uvicorn as specified in supervisor configuration.
"""
from main import app

__all__ = ['app']
