import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .auth_routes import router as auth_router
from .candidate_routes import router as candidate_router
from .database import Base, engine
from .recruiter_routes import router as recruiter_router

app = FastAPI(title="Plataforma de Recrutamento Softmarketing", version="1.0.0")

origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5500,http://127.0.0.1:5500",
).split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(candidate_router)
app.include_router(recruiter_router)


@app.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(bind=engine)