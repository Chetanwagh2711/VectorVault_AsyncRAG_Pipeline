from fastapi import FastAPI

# Import our API routes.
from app.api.routes import router


# Initialize FastAPI application.
app = FastAPI(
    title="Scalable Document Intelligence",
    description="Asynchronous RAG Application",
    version="1.0.0"
)


# Register API routes.
app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Scalable Document Intelligence API"
    }