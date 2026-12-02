import pandas as pd

from app.services.ml_engine import AgroIntelligenceEngine


def test_dashboard_omits_observations_without_temperature() -> None:
    engine = AgroIntelligenceEngine.__new__(AgroIntelligenceEngine)
    engine.obs_diaria = pd.DataFrame(
        [
            {
                "estacion_id": "000001",
                "fecha": "2026-11-29",
                "tmin_c": 4.0,
                "tmax_c": 18.0,
                "pp_mm": 1.0,
            },
            {
                "estacion_id": "000001",
                "fecha": "2026-11-30",
                "tmin_c": float("nan"),
                "tmax_c": float("nan"),
                "pp_mm": float("nan"),
            },
        ]
    )
    engine.obs_diaria["fecha"] = pd.to_datetime(engine.obs_diaria["fecha"])
    engine.estaciones = pd.DataFrame(
        [
            {
                "estacion_id": "000001",
                "nombre": "Estación de prueba",
                "provincia": "Prueba",
                "distrito": "Prueba",
                "altitud": 2500,
                "lat": -13.0,
                "lon": -74.0,
            }
        ]
    )
    engine._predict_horizons = lambda estacion_id: {
        "+1d": {
            "probabilidad_helada_pct": 60.0,
            "tmin_estimada_c": -1.0,
            "nivel_riesgo": "ALTO",
        }
    }

    dashboard = engine.get_dashboard_summary()

    assert [row["fecha"] for row in dashboard["serie_regional_14d"]] == ["2026-11-29"]
    assert dashboard["serie_regional_14d"][0]["tmax_c"] == 18.0
    assert dashboard["serie_regional_14d"][0]["tmin_c"] == 4.0
    assert dashboard["serie_regional_14d"][0]["pp_mm"] == 1.0
    assert dashboard["kpis"]["estaciones_monitoreadas"] == 1
    assert dashboard["ultimas_alertas"][0]["fecha_emision"] == "2026-11-29"
    assert dashboard["kpis"]["alertas_activas_count"] == 1


def test_prediction_uses_latest_observation_with_temperature() -> None:
    engine = AgroIntelligenceEngine.__new__(AgroIntelligenceEngine)
    engine.obs_diaria = pd.DataFrame(
        [
            {
                "estacion_id": "000001",
                "fecha": "2026-11-29",
                "tmin_c": 4.0,
                "tmax_c": 18.0,
            },
            {
                "estacion_id": "000001",
                "fecha": "2026-11-30",
                "tmin_c": float("nan"),
                "tmax_c": float("nan"),
            },
        ]
    )
    engine.obs_diaria["fecha"] = pd.to_datetime(engine.obs_diaria["fecha"])
    engine.estaciones = pd.DataFrame(
        [
            {
                "estacion_id": "000001",
                "nombre": "Estación de prueba",
                "altitud": 2500,
            }
        ]
    )
    engine.riesgo_distrital = pd.DataFrame(
        [
            {
                "distrito_norm": "PRUEBA",
                "provincia_norm": "PRUEBA",
                "estacion_id": "000001",
                "prob_riesgo_campana": 0.2,
            }
        ]
    )
    engine.indices = pd.DataFrame(
        columns=["estacion_id", "dias_helada_0c", "dias_secos_consecutivos", "spi3"]
    )
    engine.reglas = {
        "PAPA": {
            "umbral_helada_c": 0.0,
            "etapas_criticas": [],
            "acciones": {},
        }
    }
    engine._predict_horizons = lambda estacion_id, tmin=None, hr=None: {
        "+1d": {
            "probabilidad_helada_pct": 5.0,
            "tmin_estimada_c": 8.0,
            "nivel_riesgo": "BAJO",
        }
    }

    prediction = engine.predecir_integral("PRUEBA", "PRUEBA", "PAPA")

    assert prediction["ubicacion"]["fecha_base"] == "2026-11-29"
    assert prediction["riesgo_campana"]["indicadores_fenologicos"]["tmin_absoluta_c"] == 4.0
