from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import checkpoints, malls, routing, search
from app.seed import seed_demo_mall


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables and seed demonstration mall data on startup."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_mall(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SmartMall Semester 1 Prototype: Product Discovery, QR Checkpoints, and Graph-Based Indoor Navigation.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(malls.router)
app.include_router(search.router)
app.include_router(checkpoints.router)
app.include_router(routing.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    """Simple healthcheck endpoint."""
    return {"status": "ok", "service": settings.APP_NAME, "version": settings.APP_VERSION}
