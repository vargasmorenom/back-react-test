"""
AWS Lambda entry point.
Mangum adapts el ASGI de FastAPI al interface event/context de Lambda.
Desplegar con: mangum como wrapper del app de FastAPI.
"""
from mangum import Mangum
from app.main import app

handler = Mangum(app, lifespan="auto")
