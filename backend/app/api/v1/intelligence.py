from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from app.services.ml_engine import engine

router = APIRouter(tags=["AgroAlerta Inteligencia & Clima"])


@router.get("/dashboard")
def endpoint_dashboard():
    return engine.get_dashboard()


@router.get("/monitoreo/{estacion_id}")
def endpoint_monitoreo(estacion_id: str, dias: int = Query(30, ge=7, le=365)):
    try:
        return engine.get_climate_monitoring(estacion_id=estacion_id, dias=dias)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/alertas")
def endpoint_alertas():
    return {"alertas": engine.get_active_alerts()}


@router.get("/mapa")
def endpoint_mapa():
    return engine.get_agricultural_map()


@router.get("/prediccion/integral")
def endpoint_prediccion_integral(
    distrito: str = Query(..., description="Ej. LOS MOROCHUCOS, CHIARA, PUQUIO, VILCAS HUAMAN"),
    cultivo: str = Query("PAPA", description="PAPA, MAIZ AMILACEO, QUINUA, CEBADA, TRIGO, HABA"),
    tmin_simulada: Optional[float] = Query(None, description="Simulación interactiva de Tmin actual (°C)"),
    hr_simulada: Optional[float] = Query(None, description="Simulación interactiva de HR actual (%)"),
):
    try:
        return engine.predict_integral(
            distrito=distrito,
            cultivo=cultivo,
            tmin_simulada=tmin_simulada,
            hr_simulada=hr_simulada,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/prediccion/metricas")
def endpoint_metricas_modelos():
    return engine.get_model_metrics()


@router.get("/gestion-agricola")
def endpoint_gestion_agricola(provincia: Optional[str] = Query(None)):
    return engine.get_agricultural_management(provincia=provincia)


@router.get("/datasets")
def endpoint_datasets():
    return {"datasets": engine.get_datasets_audit()}


@router.get("/reportes/exportar")
def endpoint_exportar_reporte(estacion_id: str = Query("000665")):
    try:
        buf = engine.export_csv_buffer(estacion_id=estacion_id)
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=agroalerta_omm_{estacion_id}.csv"},
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))