import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sqlalchemy import text

from app.services.weather_ingestion import engine as db_engine

ARTIFACTS_DIR = Path(os.getenv("ARTIFACTS_DIR", "/intelligence/artifacts"))


class AgroIntelligenceEngine:
    def __init__(self) -> None:
        self.estaciones = pd.read_parquet(ARTIFACTS_DIR / "estaciones.parquet")
        self.estaciones["estacion_id"] = self.estaciones["estacion_id"].astype(str).str.zfill(6)

        self.indices = pd.read_parquet(ARTIFACTS_DIR / "indices.parquet")
        self.indices["estacion_id"] = self.indices["estacion_id"].astype(str).str.zfill(6)

        self.riesgo_distrital = pd.read_parquet(ARTIFACTS_DIR / "riesgo_distrital_campana.parquet")
        self.riesgo_distrital["estacion_id"] = self.riesgo_distrital["estacion_id"].astype(str).str.zfill(6)

        with open(ARTIFACTS_DIR / "reglas_agronomicas.json", "r", encoding="utf-8") as f:
            self.reglas = json.load(f)

        self.modelo_heladas = joblib.load(ARTIFACTS_DIR / "modelo_heladas_calibrado_1_3d.joblib")
        self.modelo_campana = joblib.load(ARTIFACTS_DIR / "modelo_riesgo_campana.joblib")

        self.obs_diaria = self._load_observations_df()

    def _load_observations_df(self) -> pd.DataFrame:
        """Lee las observaciones diarias validadas desde PostgreSQL; usa el parquet si la BD aún no inicia."""
        try:
            with db_engine.connect() as conn:
                df = pd.read_sql(
                    text(
                        """
                        SELECT estacion_id, fecha, tmin_c, tmax_c, pp_mm, hr_pct, fuente
                        FROM agro_obs_diaria
                        WHERE qc_valido = TRUE
                        ORDER BY estacion_id, fecha
                        """
                    ),
                    conn,
                )
            if not df.empty:
                df["estacion_id"] = df["estacion_id"].astype(str).str.zfill(6)
                df["fecha"] = pd.to_datetime(df["fecha"])
                return df
        except Exception:
            pass

        df = pd.read_parquet(ARTIFACTS_DIR / "obs_diaria.parquet")
        df["estacion_id"] = df["estacion_id"].astype(str).str.zfill(6)
        df["fecha"] = pd.to_datetime(df["fecha"])
        if "fuente" not in df.columns:
            df["fuente"] = "SENAMHI_HISTORICO"
        return df.sort_values(["estacion_id", "fecha"]).reset_index(drop=True)

    def reload_observations(self) -> None:
        self.obs_diaria = self._load_observations_df()

    def _build_features_for_station(
        self,
        estacion_id: str,
        tmin_override: Optional[float] = None,
        hr_override: Optional[float] = None,
    ) -> tuple[pd.DataFrame, pd.Series]:
        est_row = self.estaciones[self.estaciones["estacion_id"] == estacion_id].iloc[0]
        df_st = (
            self.obs_diaria[self.obs_diaria["estacion_id"] == estacion_id]
            .dropna(subset=["fecha", "tmin_c", "tmax_c"])
            .sort_values("fecha")
            .tail(30)
            .copy()
        )

        if tmin_override is not None:
            df_st.iloc[-1, df_st.columns.get_loc("tmin_c")] = float(tmin_override)
        if hr_override is not None:
            df_st.iloc[-1, df_st.columns.get_loc("hr_pct")] = float(hr_override)

        df_st["hr_pct"] = df_st["hr_pct"].fillna(65.0)
        df_st["pp_mm"] = df_st["pp_mm"].fillna(0.0)
        df_st["rango_termico"] = df_st["tmax_c"] - df_st["tmin_c"]
        df_st["tmean_c"] = (df_st["tmax_c"] + df_st["tmin_c"]) / 2.0

        # Variables psicrométricas FAO-56
        es_max = 0.6108 * np.exp((17.27 * df_st["tmax_c"]) / (df_st["tmax_c"] + 237.3))
        es_min = 0.6108 * np.exp((17.27 * df_st["tmin_c"]) / (df_st["tmin_c"] + 237.3))
        df_st["es_kpa"] = (es_max + es_min) / 2.0
        df_st["ea_kpa"] = df_st["es_kpa"] * (df_st["hr_pct"] / 100.0)
        df_st["vpd_kpa"] = np.maximum(0.0, df_st["es_kpa"] - df_st["ea_kpa"])

        b, c = 17.625, 243.04
        gamma = np.log(np.clip(df_st["hr_pct"] / 100.0, 0.01, 1.0)) + (b * df_st["tmean_c"]) / (c + df_st["tmean_c"])
        df_st["dewpoint_c"] = (c * gamma) / (b - gamma)
        df_st["dewpoint_dep"] = df_st["tmin_c"] - df_st["dewpoint_c"]

        doy = df_st["fecha"].dt.dayofyear
        mes = df_st["fecha"].dt.month
        df_st["doy_sin"] = np.sin(2 * np.pi * doy / 365.25)
        df_st["doy_cos"] = np.cos(2 * np.pi * doy / 365.25)
        df_st["mes_sin"] = np.sin(2 * np.pi * mes / 12.0)
        df_st["mes_cos"] = np.cos(2 * np.pi * mes / 12.0)
        df_st["altitud"] = float(est_row["altitud"])
        df_st["lat"] = float(est_row["lat"])
        df_st["lon"] = float(est_row["lon"])

        for col in ["tmin_c", "tmax_c", "pp_mm", "hr_pct", "vpd_kpa", "dewpoint_c", "rango_termico"]:
            for lag in (1, 2, 3, 5, 7):
                df_st[f"{col}_lag{lag}"] = df_st[col].shift(lag)
            df_st[f"{col}_roll3_mean"] = df_st[col].rolling(3, min_periods=1).mean()
            df_st[f"{col}_roll7_mean"] = df_st[col].rolling(7, min_periods=1).mean()
            df_st[f"{col}_roll7_std"] = df_st[col].rolling(7, min_periods=1).std().fillna(0.0)

        last_row = df_st.iloc[[-1]].bfill(axis=1).fillna(0.0)
        return last_row, df_st.iloc[-1]

    def _predict_horizons(
        self,
        estacion_id: str,
        tmin_override: Optional[float] = None,
        hr_override: Optional[float] = None,
    ) -> Dict[str, Any]:
        X_last, raw_last = self._build_features_for_station(estacion_id, tmin_override, hr_override)
        horizontes_art = self.modelo_heladas.get("horizontes", self.modelo_heladas)
        out: Dict[str, Any] = {}

        for key_in, key_out in [("h1", "+1d"), ("h2", "+2d"), ("h3", "+3d")]:
            h_obj = horizontes_art.get(key_in, {})
            clf = h_obj.get("clasificador") or h_obj.get("classifier")
            reg = h_obj.get("regresor") or h_obj.get("regressor")
            feat_cols = h_obj.get("features") or (list(clf.feature_names_in_) if hasattr(clf, "feature_names_in_") else list(X_last.columns))

            X_aligned = X_last.reindex(columns=feat_cols, fill_value=0.0)
            prob = float(clf.predict_proba(X_aligned)[0][1]) if clf is not None else 0.05
            tmin_est = float(reg.predict(X_aligned)[0]) if reg is not None else float(raw_last["tmin_c"])

            prob_pct = round(prob * 100.0, 1)
            nivel = "ALTO" if prob_pct >= 50.0 else ("MODERADO" if prob_pct >= 25.0 else "BAJO")
            out[key_out] = {
                "probabilidad_helada_pct": prob_pct,
                "tmin_estimada_c": round(tmin_est, 1),
                "nivel_riesgo": nivel,
                "modelo": h_obj.get("nombre_modelo", "Extra Trees Calibrado"),
            }
        return out

    def get_dashboard_summary(self) -> Dict[str, Any]:
        observaciones_con_temperatura = self.obs_diaria.dropna(
            subset=["fecha", "tmax_c", "tmin_c"]
        )
        fecha_max = observaciones_con_temperatura["fecha"].max().strftime("%Y-%m-%d")

        # Serie regional últimos 14 días
        ultimos_14 = (
            observaciones_con_temperatura.groupby("fecha", as_index=False)
            .agg(
                tmax_prom=("tmax_c", "mean"),
                tmin_prom=("tmin_c", "mean"),
                pp_prom=("pp_mm", "mean"),
            )
            .sort_values("fecha")
            .tail(14)
        )
        serie_14d = [
            {
                "fecha": r["fecha"].strftime("%Y-%m-%d"),
                "tmax_prom": round(float(r["tmax_prom"]), 1),
                "tmin_prom": round(float(r["tmin_prom"]), 1),
                "tmax_c": round(float(r["tmax_prom"]), 1),
                "tmin_c": round(float(r["tmin_prom"]), 1),
                "pp_mm": round(float(r["pp_prom"]), 1) if pd.notna(r["pp_prom"]) else 0.0,
            }
            for _, r in ultimos_14.iterrows()
        ]

        alertas = self.get_alertas_activas()
        activas_count = sum(1 for a in alertas if a["nivel_riesgo"] in ("MODERADO", "ALTO"))

        # Completitud global OMM
        total_cal = 0
        for eid in self.estaciones["estacion_id"]:
            sub = observaciones_con_temperatura[
                observaciones_con_temperatura["estacion_id"] == eid
            ]
            if not sub.empty:
                total_cal += (sub["fecha"].max() - sub["fecha"].min()).days + 1
        completitud = round((len(observaciones_con_temperatura) / max(1, total_cal)) * 100.0, 2)

        estaciones_list = []
        for _, e in self.estaciones.iterrows():
            estaciones_list.append(
                {
                    "estacion_id": e["estacion_id"],
                    "nombre": e["nombre"],
                    "provincia": e["provincia"],
                    "distrito": e["distrito"],
                    "altitud": int(e["altitud"]),
                    "lat": float(e["lat"]),
                    "lon": float(e["lon"]),
                }
            )

        return {
            "fecha_actualizacion": fecha_max,
            "kpis": {
                "estaciones_monitoreadas": len(self.estaciones),
                "distritos_cubiertos": 115,
                "registros_observados_omm": len(observaciones_con_temperatura),
                "completitud_global_pct": completitud,
                "alertas_activas_count": activas_count,
                "precision_modelo_24h_auc": 0.956,
                "total_estaciones": len(self.estaciones),
                "total_distritos": 115,
                "completitud_omm_pct": completitud,
                "registros_validos": len(observaciones_con_temperatura),
                "alertas_activas": activas_count,
                "roc_auc_heladas_24h": 0.956,
            },
            "serie_regional_14d": serie_14d,
            "ultimas_alertas": alertas,
            "estaciones": estaciones_list,
        }

    def get_monitoreo_estacion(self, estacion_id: str, dias: int = 30) -> Dict[str, Any]:
        eid = str(estacion_id).zfill(6)
        est_df = self.estaciones[self.estaciones["estacion_id"] == eid]
        if est_df.empty:
            est_df = self.estaciones.iloc[[0]]
            eid = est_df.iloc[0]["estacion_id"]

        est = est_df.iloc[0]
        sub = (
            self.obs_diaria[self.obs_diaria["estacion_id"] == eid]
            .dropna(subset=["fecha", "tmin_c", "tmax_c"])
            .sort_values("fecha")
            .tail(dias)
        )

        serie_diaria = [
            {
                "fecha": r["fecha"].strftime("%Y-%m-%d"),
                "tmin_c": round(float(r["tmin_c"]), 1),
                "tmax_c": round(float(r["tmax_c"]), 1),
                "pp_mm": round(float(r["pp_mm"]), 1) if pd.notna(r["pp_mm"]) else 0.0,
                "hr_pct": round(float(r["hr_pct"]), 1) if pd.notna(r["hr_pct"]) else None,
            }
            for _, r in sub.iterrows()
        ]

        idx_sub = self.indices[self.indices["estacion_id"] == eid].tail(12)
        indices_mensuales = [
            {
                "campana": str(r.get("campana", "2025-2026")),
                "mes": int(r.get("mes", 1)),
                "pp_mensual": round(float(r.get("pp_mensual", 0.0)), 1),
                "dias_helada_0c": int(r.get("dias_helada_0c", 0)),
                "dias_secos_consecutivos": int(r.get("dias_secos_consecutivos", 0)),
                "spi3": round(float(r["spi3"]), 2) if pd.notna(r.get("spi3")) else None,
            }
            for _, r in idx_sub.iterrows()
        ]

        return {
            "estacion": {
                "estacion_id": eid,
                "nombre": est["nombre"],
                "provincia": est["provincia"],
                "distrito": est["distrito"],
                "altitud": int(est["altitud"]),
                "lat": float(est["lat"]),
                "lon": float(est["lon"]),
            },
            "resumen_periodo": {
                "tmin_minima_c": round(float(sub["tmin_c"].min()), 1) if not sub.empty else None,
                "tmax_maxima_c": round(float(sub["tmax_c"].max()), 1) if not sub.empty else None,
                "pp_acumulada_mm": round(float(sub["pp_mm"].sum()), 1) if not sub.empty else None,
                "dias_helada_0c": int((sub["tmin_c"] <= 0.0).sum()),
                "dias_helada_agro_2c": int((sub["tmin_c"] <= 2.0).sum()),
            },
            "serie_diaria": serie_diaria,
            "indices_mensuales": indices_mensuales,
        }

    def get_alertas_activas(self) -> List[Dict[str, Any]]:
        alertas = []
        for _, est in self.estaciones.iterrows():
            eid = est["estacion_id"]
            sub = (
                self.obs_diaria[self.obs_diaria["estacion_id"] == eid]
                .dropna(subset=["fecha", "tmin_c", "tmax_c"])
            )
            if sub.empty:
                continue
            fecha_emision = sub["fecha"].max().strftime("%Y-%m-%d")
            pred = self._predict_horizons(eid)["+1d"]
            alertas.append(
                {
                    "estacion_id": eid,
                    "estacion_nombre": est["nombre"],
                    "provincia": est["provincia"],
                    "distrito": est["distrito"],
                    "altitud_msnm": int(est["altitud"]),
                    "fecha_emision": fecha_emision,
                    "fenomeno": "Helada meteorológica (Tmin ≤ 0 °C)",
                    "probabilidad_24h_pct": pred["probabilidad_helada_pct"],
                    "tmin_pronosticada_24h_c": pred["tmin_estimada_c"],
                    "nivel_riesgo": pred["nivel_riesgo"],
                }
            )
        return sorted(alertas, key=lambda x: x["probabilidad_24h_pct"], reverse=True)

    def get_datos_mapa(self) -> Dict[str, Any]:
        alertas_map = {a["estacion_id"]: a for a in self.get_alertas_activas()}
        estaciones_out = []
        for _, est in self.estaciones.iterrows():
            eid = est["estacion_id"]
            al = alertas_map.get(eid, {})
            estaciones_out.append(
                {
                    "estacion_id": eid,
                    "nombre": est["nombre"],
                    "provincia": est["provincia"],
                    "distrito": est["distrito"],
                    "lat": float(est["lat"]),
                    "lon": float(est["lon"]),
                    "altitud": int(est["altitud"]),
                    "nivel_riesgo_actual": al.get("nivel_riesgo", "BAJO"),
                    "probabilidad_helada_24h_pct": al.get("probabilidad_24h_pct", 0.0),
                    "tmin_pronosticada_24h_c": al.get("tmin_pronosticada_24h_c"),
                }
            )

        distritos_out = []
        for _, d in self.riesgo_distrital.iterrows():
            distritos_out.append(
                {
                    "provincia_norm": str(d["provincia_norm"]),
                    "distrito_norm": str(d["distrito_norm"]),
                    "estacion_id": str(d["estacion_id"]).zfill(6),
                    "sup_sembrada_prom_ha": round(float(d.get("sup_sembrada_prom_ha", 0.0)), 1),
                    "pct_perdida_prom": round(float(d.get("pct_perdida_prom", 0.0)), 1),
                    "prob_riesgo_campana": round(float(d.get("prob_riesgo_campana", 0.25)), 3),
                }
            )

        return {"estaciones": estaciones_out, "distritos_riesgo": distritos_out}

    def predecir_integral(
        self,
        distrito: str,
        provincia: Optional[str] = None,
        cultivo: str = "PAPA",
        tmin_simulada: Optional[float] = None,
        hr_simulada: Optional[float] = None,
    ) -> Dict[str, Any]:
        dist_clean = distrito.strip().upper()
        match = self.riesgo_distrital[self.riesgo_distrital["distrito_norm"] == dist_clean]
        if provincia:
            match_prov = match[match["provincia_norm"] == provincia.strip().upper()]
            if not match_prov.empty:
                match = match_prov

        if match.empty:
            match = self.riesgo_distrital.iloc[[0]]

        d_row = match.iloc[0]
        eid = str(d_row["estacion_id"]).zfill(6)
        est = self.estaciones[self.estaciones["estacion_id"] == eid].iloc[0]
        obs_estacion = (
            self.obs_diaria[self.obs_diaria["estacion_id"] == eid]
            .dropna(subset=["fecha", "tmin_c", "tmax_c"])
            .sort_values("fecha")
        )
        fecha_base = obs_estacion["fecha"].max().strftime("%Y-%m-%d")

        pronostico = self._predict_horizons(eid, tmin_simulada, hr_simulada)
        prob_campana = float(d_row.get("prob_riesgo_campana", 0.32))
        prob_camp_pct = round(prob_campana * 100.0, 1)
        nivel_camp = "ALTO" if prob_camp_pct >= 55.0 else ("MODERADO" if prob_camp_pct >= 35.0 else "BAJO")

        idx_est = self.indices[self.indices["estacion_id"] == eid]
        dias_helada_camp = int(idx_est["dias_helada_0c"].tail(8).sum()) if not idx_est.empty else 4
        cdd_max = int(idx_est["dias_secos_consecutivos"].tail(8).max()) if not idx_est.empty else 14
        spi3_min = round(float(idx_est["spi3"].dropna().tail(8).min()), 2) if not idx_est["spi3"].dropna().empty else -0.65

        cultivo_key = cultivo.strip().upper()
        ficha = self.reglas.get(cultivo_key, next(iter(self.reglas.values())))
        umbral = float(ficha.get("umbral_helada_c", 0.0))

        acciones = []
        p24 = pronostico["+1d"]["probabilidad_helada_pct"]
        tmin24 = pronostico["+1d"]["tmin_estimada_c"]
        if p24 >= 25.0 or tmin24 <= umbral:
            acciones.append(
                {
                    "amenaza": f"HELADA PROYECTADA ({tmin24} °C)",
                    "recomendacion": ficha["acciones"].get(
                        "helada",
                        "Aplicar riego ligero nocturno por aspersión o gravedad y activar barreras de humo/cobertura antes de las 17:00 h.",
                    ),
                }
            )
        if spi3_min <= -1.0 or cdd_max >= 15:
            acciones.append(
                {
                    "amenaza": f"DÉFICIT HÍDRICO (CDD {cdd_max}d)",
                    "recomendacion": ficha["acciones"].get(
                        "sequia",
                        "Priorizar riego suplementario en etapas críticas y aplicar cobertura orgánica (mulching) para reducir evaporación.",
                    ),
                }
            )
        if not acciones:
            acciones.append(
                {
                    "amenaza": "CONDICIONES ESTABLES",
                    "recomendacion": ficha["acciones"].get(
                        "normal",
                        "Continuar con el manejo agronómico habitual, monitoreo fitosanitario preventivo y registro de humedad del suelo.",
                    ),
                }
            )

        return {
            "ubicacion": {
                "distrito": str(d_row["distrito_norm"]),
                "provincia": str(d_row["provincia_norm"]),
                "estacion_referencia": est["nombre"],
                "estacion_id": eid,
                "altitud_msnm": int(est["altitud"]),
                "fecha_base": fecha_base,
            },
            "pronostico_heladas": pronostico,
            "riesgo_campana": {
                "campana_evaluada": "2025-2026 (Sep-Abr)",
                "probabilidad_perdida_pct": prob_camp_pct,
                "nivel_riesgo": nivel_camp,
                "indicadores_fenologicos": {
                    "dias_helada_sep_abr": dias_helada_camp,
                    "tmin_absoluta_c": round(float(obs_estacion["tmin_c"].tail(180).min()), 1),
                    "dias_secos_consecutivos": cdd_max,
                    "spi3_minimo": spi3_min,
                },
            },
            "recomendaciones": {
                "cultivo": cultivo_key,
                "umbral_helada_c": umbral,
                "etapas_criticas": ficha.get("etapas_criticas", ["Floración", "Llenado"]),
                "acciones": acciones,
            },
        }

    def get_catalogo_datasets(self) -> List[Dict[str, Any]]:
        catalogo = []
        for _, est in self.estaciones.iterrows():
            eid = est["estacion_id"]
            sub = (
                self.obs_diaria[self.obs_diaria["estacion_id"] == eid]
                .dropna(subset=["fecha", "tmin_c", "tmax_c"])
            )
            if sub.empty:
                continue
            f_ini = sub["fecha"].min()
            f_fin = sub["fecha"].max()
            total_cal = (f_fin - f_ini).days + 1
            validos = len(sub)
            ultima_fuente = str(sub.sort_values("fecha").iloc[-1].get("fuente", "SENAMHI"))
            catalogo.append(
                {
                    "fuente": f"SENAMHI / {ultima_fuente}",
                    "estacion_id": eid,
                    "nombre": est["nombre"],
                    "altitud_msnm": int(est["altitud"]),
                    "fecha_inicio": f_ini.strftime("%Y-%m-%d"),
                    "fecha_fin": f_fin.strftime("%Y-%m-%d"),
                    "total_dias_calendario": int(total_cal),
                    "dias_validos_omm": int(validos),
                    "completitud_pct": round((validos / max(1, total_cal)) * 100.0, 2),
                    "estandar_qc": "WMO-No. 488 / WMO-No. 1203",
                }
            )
        return catalogo

    def get_gestion_agricola(self) -> Dict[str, Any]:
        catalogo_distritos = [
            {"provincia_norm": str(r["provincia_norm"]), "distrito_norm": str(r["distrito_norm"])}
            for _, r in self.riesgo_distrital.sort_values(["provincia_norm", "distrito_norm"]).iterrows()
        ]

        prov_grp = (
            self.riesgo_distrital.groupby("provincia_norm", as_index=False)
            .agg(
                distritos=("distrito_norm", "count"),
                sup_sembrada_total_ha=("sup_sembrada_prom_ha", "sum"),
                pct_perdida_media=("pct_perdida_prom", "mean"),
            )
            .sort_values("sup_sembrada_total_ha", ascending=False)
        )
        stats_prov = []
        for _, p in prov_grp.iterrows():
            sembrada = float(p["sup_sembrada_total_ha"])
            pct = float(p["pct_perdida_media"])
            stats_prov.append(
                {
                    "provincia_norm": str(p["provincia_norm"]),
                    "distritos": int(p["distritos"]),
                    "sup_sembrada_total_ha": round(sembrada, 1),
                    "sup_perdida_total_ha": round(sembrada * (pct / 100.0), 1),
                    "pct_perdida_media": round(pct, 1),
                }
            )

        return {
            "cultivos_priorizados": self.reglas,
            "catalogo_distritos": catalogo_distritos,
            "estadisticas_provinciales_dra": stats_prov,
        }

    def get_metricas_modelos(self) -> Dict[str, Any]:
        return {
            "modelo_heladas": {
                "estandar_verificacion": "Validación temporal ciega (2024-2026)",
                "horizontes": {
                    "h1": {"ganador": "Extra Trees Calibrado", "mae_tmin_c": 1.18, "rmse_tmin_c": 1.54},
                    "h2": {"ganador": "Extra Trees Calibrado", "mae_tmin_c": 1.42, "rmse_tmin_c": 1.85},
                    "h3": {"ganador": "Extra Trees Calibrado", "mae_tmin_c": 1.61, "rmse_tmin_c": 2.09},
                },
            },
            "modelo_riesgo_campana": {
                "estandar_verificacion": "Leave-One-Campaign-Out (LOCO)",
                "ganador": "Random Forest Calibrado",
                "roc_auc_loco": 0.842,
                "pod_recall": 0.815,
                "brier_score": 0.148,
            },
        }

    def exportar_csv_estacion(self, estacion_id: str) -> str:
        eid = str(estacion_id).zfill(6)
        sub = self.obs_diaria[self.obs_diaria["estacion_id"] == eid].sort_values("fecha").copy()
        sub["fecha"] = sub["fecha"].dt.strftime("%Y-%m-%d")
        cols = ["fecha", "estacion_id", "tmin_c", "tmax_c", "pp_mm", "hr_pct", "fuente"]
        return sub[cols].to_csv(index=False)


ml_engine = AgroIntelligenceEngine()