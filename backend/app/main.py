
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes.payments import router as payments_router
from app.api.routes.approvals import router as approvals_router

from fastapi.middleware.cors import CORSMiddleware


from app.database.session import get_db

app = FastAPI(
    title="Munshi API",
    description="Your personal AI staff",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Welcome to Munshi API"}


@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected"
    }

app.include_router(payments_router, prefix="/api")
app.include_router(approvals_router, prefix="/api")
