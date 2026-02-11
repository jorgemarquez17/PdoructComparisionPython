"""
AWS Lambda Handler.

Usa Mangum para adaptar FastAPI a AWS Lambda + API Gateway.
Este archivo es el entry point cuando se despliega en AWS Lambda.
"""
from mangum import Mangum

from app.main import app

# Handler para AWS Lambda
# Mangum traduce los eventos de API Gateway a requests ASGI
handler = Mangum(app, lifespan="off")
