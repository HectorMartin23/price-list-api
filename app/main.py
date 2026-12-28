"""Application entry point.

Creates the FastAPI application and registers the API routers.
"""

from fastapi import FastAPI

from app.routers import health, price_lists

app = FastAPI(
    title="Price List API",
    description=(
        "Validate supplier price lists and compare them against a previous "
        "version, flagging large increases, discontinued items and row errors."
    ),
    version="1.0.0",
)

app.include_router(health.router)
app.include_router(price_lists.router)
