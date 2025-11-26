from fastapi import FastAPI
from .routes import conversations, focus_groups, calibration
from ..config.settings import settings
import os

app = FastAPI(
    title="Smart Persona API",
    description="AI-driven synthetic consumer research platform",
    version="0.1.0"
)

# Configure LangSmith if enabled
if settings.LANGCHAIN_TRACING_V2:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
    if settings.LANGCHAIN_API_KEY:
        os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY

app.include_router(conversations.router)
app.include_router(focus_groups.router)
app.include_router(calibration.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": settings.ENVIRONMENT}
