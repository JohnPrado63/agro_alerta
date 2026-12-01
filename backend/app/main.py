from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.intelligence import router as intelligence_router
from app.services.ml_engine import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine.load()
    yield


app = FastAPI(
    title="AgroAlerta API",
    description="Plataforma de monitoreo agroclimático y alerta temprana de heladas para Ayacucho",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health", tags=["Sistema"])
def health_check():
    return {
        "status": "ok",
        "service": "AgroAlerta API",
        "ml_engine_loaded": engine.loaded,
        "estaciones_activas": len(engine.estaciones) if engine.loaded else 0,
    }


app.include_router(intelligence_router, prefix="/api/v1")