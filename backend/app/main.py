import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.intelligence import router as intelligence_router
from app.services.ml_engine import ml_engine
from app.services.weather_ingestion import daily_scheduler_loop, init_db_and_seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db_and_seed()
    ml_engine.reload_observations()
    scheduler_task = asyncio.create_task(daily_scheduler_loop())
    try:
        yield
    finally:
        scheduler_task.cancel()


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
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health", tags=["Sistema"])
def health_check():
    return {
        "status": "ok",
        "service": "AgroAlerta API",
        "ml_engine_loaded": True,
        "estaciones_activas": len(ml_engine.estaciones),
        "registros_diarios_bd": len(ml_engine.obs_diaria),
        "scheduler_diario": "07:30 America/Lima",
    }


app.include_router(intelligence_router, prefix="/api/v1")