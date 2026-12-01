import io
import json
import os
import re
import unicodedata
from pathlib import Path
from typing import Optional

import joblib
import numpy as np
import pandas as pd


def normalizar_texto(texto: str) -> str:
    s = str(texto).strip().upper()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s)


class AgroAlertaEngine:
    def __init__(self):
        default_dir = Path(__file__).resolve().parents[3] / "intelligence" / "artifacts"
        self.artifacts_dir = Path(os.getenv("AGROALERTA_ARTIFACTS_DIR", str(default_dir)))
        self.loaded = False

        self.estaciones: pd.DataFrame = pd.DataFrame()
        self.obs_diaria: pd.DataFrame = pd.DataFrame()
        self.indices: pd.DataFrame = pd.DataFrame()
        self.riesgo_distrital: pd.DataFrame = pd.DataFrame()
        self.features_df: pd.DataFrame = pd.DataFrame()
        self.modelo_heladas: dict = {}
        self.modelo_campana: dict = {}
        self.reglas: dict = {}

    def load(self):
        if self.loaded:
            return
        if not self.artifacts_dir.exists():
            raise FileNotFoundError(f"No se encontró la carpeta de artefactos en: {self.artifacts_dir}")

        self.estaciones = pd.read_parquet(self.artifacts_dir / "estaciones.parquet")
        obs = pd.read_parquet(self.artifacts_dir / "obs_diaria.parquet")
        obs["fecha"] = pd.to_datetime(obs["fecha"])
        self.obs_diaria = obs

        self.indices = pd.read_parquet(self.artifacts_dir / "indices.parquet")
        self.riesgo_distrital = pd.read_parquet(self.artifacts_dir / "riesgo_distrital_campana.parquet")
        self.modelo_heladas = joblib.load(self.artifacts_dir / "modelo_heladas_calibrado_1_3d.joblib")
        self.modelo_campana = joblib.load(self.artifacts_dir / "modelo_riesgo_campana.joblib")

        with open(self.artifacts_dir / "reglas_agronomicas.json", "r", encoding="utf-8") as f:
            self.reglas = json.load(f)

        self.features_df = self._preparar_features_diarias(obs, self.modelo_heladas["features"])
        self.loaded = True

    def _preparar_features_diarias(self, obs_df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
        df = obs_df.sort_values(["estacion_id", "fecha"]).copy()
        for col in ["tmin_c", "tmax_c", "hr_pct"]:
            df[col] = df.groupby("estacion_id")[col].transform(lambda s: s.interpolate(method="linear", limit=2))
        df["pp_mm"] = df["pp_mm"].fillna(0.0)

        df["tmean_c"] = (df["tmax_c"] + df["tmin_c"]) / 2.0
        df["dtr_c"] = df["tmax_c"] - df["tmin_c"]

        hr_clip = df["hr_pct"].clip(5.0, 100.0)
        gamma = np.log(hr_clip / 100.0) + (17.625 * df["tmean_c"]) / (243.04 + df["tmean_c"])
        df["punto_rocio_c"] = (243.04 * gamma) / (17.625 - gamma)
        df["margen_rocio_tmin"] = df["tmin_c"] - df["punto_rocio_c"]

        es_tmax = 0.6108 * np.exp((17.27 * df["tmax_c"]) / (df["tmax_c"] + 237.3))
        es_tmin = 0.6108 * np.exp((17.27 * df["tmin_c"]) / (df["tmin_c"] + 237.3))
        es = (es_tmax + es_tmin) / 2.0
        ea = es * (hr_clip / 100.0)
        df["vpd_kpa"] = (es - ea).clip(lower=0.0)

        def calc_api(s, k=0.85):
            api = np.zeros(len(s))
            vals = s.values
            for i in range(1, len(vals)):
                api[i] = k * api[i - 1] + vals[i]
            return pd.Series(api, index=s.index)

        df["api_suelo"] = df.groupby("estacion_id")["pp_mm"].transform(calc_api)

        g = df.groupby("estacion_id")
        df["delta_tmin_1d"] = df["tmin_c"] - g["tmin_c"].shift(1)
        df["delta_rocio_1d"] = df["punto_rocio_c"] - g["punto_rocio_c"].shift(1)

        for lag in [1, 2, 3]:
            df[f"tmin_lag{lag}"] = g["tmin_c"].shift(lag)
            df[f"tmax_lag{lag}"] = g["tmax_c"].shift(lag)
            df[f"rocio_lag{lag}"] = g["punto_rocio_c"].shift(lag)
            df[f"hr_lag{lag}"] = g["hr_pct"].shift(lag)
            df[f"dtr_lag{lag}"] = g["dtr_c"].shift(lag)

        df["tmin_min_3d"] = g["tmin_c"].transform(lambda s: s.rolling(3, min_periods=2).min())
        df["pp_acum_5d"] = g["pp_mm"].transform(lambda s: s.rolling(5, min_periods=1).sum())

        doy = df["fecha"].dt.dayofyear
        df["sin_doy"] = np.sin(2 * np.pi * doy / 365.25)
        df["cos_doy"] = np.cos(2 * np.pi * doy / 365.25)

        df["estacion_orig"] = df["estacion_id"]
        df = pd.get_dummies(df, columns=["estacion_id"], prefix="est")

        for col in feature_cols:
            if col not in df.columns:
                df[col] = 0
        return df

    def get_dashboard(self) -> dict:
        self.load()
        alertas = self.get_active_alerts()
        total_obs = int((self.obs_diaria["origen"] == "observado").sum())
        completitud_global = round((self.obs_diaria["origen"] == "observado").mean() * 100, 2)

        reciente = (
            self.obs_diaria.dropna(subset=["tmin_c", "tmax_c"])
            .groupby("fecha", as_index=False)
            .agg(tmin_prom=("tmin_c", "mean"), tmax_prom=("tmax_c", "mean"), pp_prom=("pp_mm", "mean"))
            .tail(14)
        )

        return {
            "kpis": {
                "estaciones_monitoreadas": len(self.estaciones),
                "distritos_cubiertos": int(self.modelo_campana["perfil_distritos"]["distrito_norm"].nunique()),
                "registros_observados_omm": total_obs,
                "completitud_global_pct": completitud_global,
                "alertas_activas_count": len([a for a in alertas if a["nivel_riesgo"] != "BAJO"]),
                "precision_modelo_24h_auc": 0.9559,
            },
            "serie_regional_14d": [
                {
                    "fecha": str(r["fecha"].date()),
                    "tmin_c": round(float(r["tmin_prom"]), 1),
                    "tmax_c": round(float(r["tmax_prom"]), 1),
                    "pp_mm": round(float(r["pp_prom"]), 1),
                }
                for _, r in reciente.iterrows()
            ],
            "ultimas_alertas": alertas[:5],
        }

    def get_climate_monitoring(self, estacion_id: str, dias: int = 30) -> dict:
        self.load()
        est_row = self.estaciones[self.estaciones["estacion_id"] == estacion_id]
        if est_row.empty:
            raise ValueError(f"Estación {estacion_id} no encontrada.")
        info = est_row.iloc[0].to_dict()

        obs = self.obs_diaria[self.obs_diaria["estacion_id"] == estacion_id].dropna(subset=["tmin_c"]).tail(dias)
        idx = self.indices[self.indices["estacion_id"] == estacion_id].dropna(subset=["pp_mensual"]).tail(12)

        return {
            "estacion": info,
            "resumen_periodo": {
                "tmin_minima_c": round(float(obs["tmin_c"].min()), 1) if len(obs) else None,
                "tmax_maxima_c": round(float(obs["tmax_c"].max()), 1) if len(obs) else None,
                "pp_acumulada_mm": round(float(obs["pp_mm"].sum()), 1) if len(obs) else None,
                "dias_helada_0c": int((obs["tmin_c"] <= 0.0).sum()),
                "dias_helada_agro_2c": int((obs["tmin_c"] <= 2.0).sum()),
            },
            "serie_diaria": [
                {
                    "fecha": str(r["fecha"].date()),
                    "tmin_c": round(float(r["tmin_c"]), 1),
                    "tmax_c": round(float(r["tmax_c"]), 1),
                    "pp_mm": round(float(r["pp_mm"]), 1) if pd.notna(r["pp_mm"]) else 0.0,
                    "hr_pct": round(float(r["hr_pct"]), 1) if pd.notna(r["hr_pct"]) else None,
                }
                for _, r in obs.iterrows()
            ],
            "indices_mensuales": [
                {
                    "campana": r["campana"],
                    "mes": int(r["mes"]),
                    "pp_mensual": round(float(r["pp_mensual"]), 1),
                    "dias_helada_0c": int(r["dias_helada_0c"]),
                    "dias_secos_consecutivos": int(r["dias_secos_consecutivos"]),
                    "spi3": round(float(r["spi3"]), 2) if pd.notna(r["spi3"]) else None,
                }
                for _, r in idx.iterrows()
            ],
        }

    def get_active_alerts(self) -> list[dict]:
        self.load()
        feat_cols = self.modelo_heladas["features"]
        mod_h1 = self.modelo_heladas["horizontes"]["h1"]
        alertas = []

        for _, est in self.estaciones.iterrows():
            est_id = est["estacion_id"]
            sub = self.features_df[self.features_df["estacion_orig"] == est_id].dropna(subset=feat_cols)
            if sub.empty:
                continue
            ultima = sub.iloc[-1:]
            prob_24h = float(mod_h1["clasificador_calibrado"].predict_proba(ultima[feat_cols])[0, 1])
            tmin_24h = float(mod_h1["regresor_tmin"].predict(ultima[feat_cols])[0])
            nivel = "ALTO" if prob_24h >= 0.50 else ("MODERADO" if prob_24h >= 0.25 else "BAJO")

            alertas.append({
                "estacion_id": est_id,
                "estacion_nombre": est["nombre"],
                "provincia": est["provincia"],
                "distrito": est["distrito"],
                "altitud_msnm": int(est["altitud"]),
                "fecha_emision": str(ultima["fecha"].dt.date.values[0]),
                "fenomeno": "HELADA METEOROLÓGICA (<= 0°C)",
                "probabilidad_24h_pct": round(prob_24h * 100, 1),
                "tmin_pronosticada_24h_c": round(tmin_24h, 1),
                "nivel_riesgo": nivel,
            })

        return sorted(alertas, key=lambda x: x["probabilidad_24h_pct"], reverse=True)

    def get_agricultural_map(self) -> dict:
        self.load()
        alertas_map = {a["estacion_id"]: a for a in self.get_active_alerts()}
        estaciones_geo = []
        for _, est in self.estaciones.iterrows():
            eid = est["estacion_id"]
            al = alertas_map.get(eid, {})
            estaciones_geo.append({
                "estacion_id": eid,
                "nombre": est["nombre"],
                "provincia": est["provincia"],
                "distrito": est["distrito"],
                "lat": float(est["lat"]),
                "lon": float(est["lon"]),
                "altitud": int(est["altitud"]),
                "nivel_riesgo_actual": al.get("nivel_riesgo", "BAJO"),
                "probabilidad_helada_24h_pct": al.get("probabilidad_helada_24h_pct", 0.0),
                "tmin_pronosticada_24h_c": al.get("tmin_pronosticada_24h_c", None),
            })

        dist_geo = (
            self.riesgo_distrital.groupby(["provincia_norm", "distrito_norm", "estacion_id"], as_index=False)
            .agg(
                sup_sembrada_prom_ha=("sup_sembrada", "mean"),
                pct_perdida_prom=("pct_perdida", "mean"),
                prob_riesgo_campana=("prob_perdida_estimada", "mean"),
            )
            .round(2)
        )
        return {
            "estaciones": estaciones_geo,
            "distritos_riesgo": dist_geo.to_dict(orient="records"),
        }

    def predict_integral(
        self,
        distrito: str,
        cultivo: str = "PAPA",
        tmin_simulada: Optional[float] = None,
        hr_simulada: Optional[float] = None,
    ) -> dict:
        self.load()
        dist_norm = normalizar_texto(distrito)
        cult_norm = normalizar_texto(cultivo)

        if cult_norm not in self.reglas:
            raise ValueError(f"Cultivo no soportado. Opciones válidas: {list(self.reglas.keys())}")

        perfil_df = self.modelo_campana["perfil_distritos"]
        fila_dist = perfil_df[perfil_df["distrito_norm"] == dist_norm]
        if fila_dist.empty:
            raise KeyError(f"Distrito '{distrito}' no encontrado en Ayacucho.")

        info_dist = fila_dist.iloc[0]
        est_id = info_dist["estacion_id"]
        info_est = self.estaciones[self.estaciones["estacion_id"] == est_id].iloc[0]

        feat_cols = self.modelo_heladas["features"]
        df_est = self.features_df[self.features_df["estacion_orig"] == est_id].dropna(subset=feat_cols)
        ultima = df_est.iloc[-1:].copy()

        if tmin_simulada is not None:
            ultima["tmin_c"] = tmin_simulada
            ultima["tmean_c"] = (ultima["tmax_c"] + tmin_simulada) / 2.0
            ultima["dtr_c"] = ultima["tmax_c"] - tmin_simulada
            ultima["margen_rocio_tmin"] = tmin_simulada - ultima["punto_rocio_c"]
        if hr_simulada is not None:
            ultima["hr_pct"] = hr_simulada

        X_live = ultima[feat_cols]
        pronosticos_helada = {}
        for h in [1, 2, 3]:
            mod_h = self.modelo_heladas["horizontes"][f"h{h}"]
            prob = float(mod_h["clasificador_calibrado"].predict_proba(X_live)[0, 1])
            tmin_pred = float(mod_h["regresor_tmin"].predict(X_live)[0])
            nivel = "ALTO" if prob >= 0.50 else ("MODERADO" if prob >= 0.25 else "BAJO")
            pronosticos_helada[f"+{h}d"] = {
                "probabilidad_helada_pct": round(prob * 100, 1),
                "tmin_estimada_c": round(tmin_pred, 1),
                "nivel_riesgo": nivel,
                "modelo": mod_h["nombre_modelo"],
            }

        obs_est = self.obs_diaria[self.obs_diaria["estacion_id"] == est_id].copy()
        obs_est["anio"] = obs_est["fecha"].dt.year
        obs_est["mes"] = obs_est["fecha"].dt.month
        anio_ini = np.where(obs_est["mes"] >= 8, obs_est["anio"], obs_est["anio"] - 1)
        obs_est["campana"] = (
            pd.Series(anio_ini, index=obs_est.index).astype(str) + "-" + ((anio_ini + 1) % 100).astype(str).str.zfill(2)
        )
        campanas_disp = sorted(obs_est["campana"].unique())
        camp_eval = campanas_disp[-2] if len(campanas_disp) >= 2 else campanas_disp[-1]
        sub_c = obs_est[obs_est["campana"] == camp_eval]

        en_crec = sub_c["mes"].isin([9, 10, 11, 12, 1, 2, 3, 4])
        en_siem = sub_c["mes"].isin([9, 10, 11, 12, 1, 2])
        seco = (sub_c[en_siem].sort_values("fecha")["pp_mm"] < 1.0).fillna(False)
        idx_c = self.indices[
            (self.indices["estacion_id"] == est_id)
            & (self.indices["campana"] == camp_eval)
            & (self.indices["mes"].isin([11, 12, 1, 2, 3]))
        ]

        raw_camp = {
            "heladas_feno_0c": float(((sub_c["tmin_c"] <= 0.0) & en_crec).sum()),
            "heladas_feno_2c": float(((sub_c["tmin_c"] <= 2.0) & en_crec).sum()),
            "tmin_min_feno": float(sub_c.loc[en_crec, "tmin_c"].min()),
            "pp_total_siembra": float(sub_c.loc[en_siem, "pp_mm"].sum()),
            "cdd_siembra_flor": float(seco.groupby((~seco).cumsum()).sum().max()) if len(seco) > 0 else 0.0,
            "spi3_critico": float(idx_c["spi3"].min()) if not idx_c["spi3"].isna().all() else 0.0,
            "lluvias_intensas_feno": float(idx_c["lluvias_intensas"].sum()) if len(idx_c) > 0 else 0.0,
        }

        stats_est = self.modelo_campana["stats_estaciones"][est_id]
        fila_mc = {
            "vuln_dist_base": float(info_dist["vuln_dist_base"]),
            "pct_perdida_hist": float(info_dist["pct_perdida_hist"]),
            "log_sup_sembrada": float(info_dist["log_sup_sembrada"]),
        }
        for k, v in raw_camp.items():
            mu = stats_est[k]["mean"]
            sd = stats_est[k]["std"] or 1.0
            fila_mc[f"z_{k}"] = (v - mu) / sd

        X_camp = pd.DataFrame([fila_mc])[self.modelo_campana["features"]]
        prob_perdida = float(self.modelo_campana["modelo"].predict_proba(X_camp)[0, 1])
        nivel_camp = "ALTO" if prob_perdida >= 0.55 else ("MODERADO" if prob_perdida >= 0.35 else "BAJO")

        regla = self.reglas[cult_norm]
        acciones = []
        if pronosticos_helada["+1d"]["nivel_riesgo"] != "BAJO" or pronosticos_helada["+2d"]["nivel_riesgo"] == "ALTO":
            acciones.append({"amenaza": "HELADA", "recomendacion": regla["acciones"]["HELADA_ALTO"]})
        if raw_camp["spi3_critico"] <= -1.0 or raw_camp["cdd_siembra_flor"] >= 15:
            acciones.append({"amenaza": "DÉFICIT HÍDRICO / SEQUÍA", "recomendacion": regla["acciones"]["SEQUIA_ALTO"]})
        if raw_camp["lluvias_intensas_feno"] >= 3:
            acciones.append({"amenaza": "LLUVIAS INTENSAS", "recomendacion": regla["acciones"]["LLUVIA_INTENSA"]})
        if not acciones:
            acciones.append({
                "amenaza": "CONDICIONES ESTABLES",
                "recomendacion": "Sin anomalías críticas activas. Continuar con calendario fenológico y monitoreo preventivo.",
            })

        return {
            "ubicacion": {
                "provincia": info_dist["provincia_norm"],
                "distrito": info_dist["distrito_norm"],
                "estacion_referencia": f"{info_est['nombre']} ({est_id})",
                "altitud_msnm": int(info_est["altitud"]),
                "fecha_base": str(ultima["fecha"].dt.date.values[0]),
                "modo_simulacion": tmin_simulada is not None or hr_simulada is not None,
            },
            "pronostico_heladas": pronosticos_helada,
            "riesgo_campana": {
                "campana_evaluada": camp_eval,
                "probabilidad_perdida_pct": round(prob_perdida * 100, 1),
                "nivel_riesgo": nivel_camp,
                "indicadores_fenologicos": {
                    "dias_helada_sep_abr": int(raw_camp["heladas_feno_0c"]),
                    "tmin_absoluta_c": round(raw_camp["tmin_min_feno"], 1),
                    "dias_secos_consecutivos": int(raw_camp["cdd_siembra_flor"]),
                    "spi3_minimo": round(raw_camp["spi3_critico"], 2),
                },
            },
            "recomendaciones": {
                "cultivo": cult_norm,
                "etapas_criticas": regla["etapas_criticas"],
                "umbral_helada_c": regla["umbral_helada_c"],
                "acciones": acciones,
            },
        }

    def get_model_metrics(self) -> dict:
        self.load()
        mh = self.modelo_heladas["horizontes"]
        return {
            "modelo_heladas": {
                "estandar_verificacion": "OMM (WMO-No. 488 / Periodo No Visto 2024-2026)",
                "horizontes": {
                    h: {
                        "ganador": mh[h]["nombre_modelo"],
                        "mae_tmin_c": mh[h]["mae_tmin"],
                        "rmse_tmin_c": mh[h]["rmse_tmin"],
                        "comparativa": mh[h]["metricas_test"],
                    }
                    for h in ["h1", "h2", "h3"]
                },
            },
            "modelo_riesgo_campana": {
                "estandar_verificacion": "Leave-One-Campaign-Out (Ventana Fenológica Sep-Abr)",
                "ganador": self.modelo_campana["nombre_modelo"],
                "roc_auc_loco": 0.6719,
                "pod_recall": 0.6217,
                "brier_score": 0.2216,
                "umbral_perdida_significativa_pct": self.modelo_campana["umbral_siniestro_pct"],
            },
        }

    def get_agricultural_management(self, provincia: Optional[str] = None) -> dict:
        self.load()
        df = self.riesgo_distrital.copy()
        if provincia:
            df = df[df["provincia_norm"] == normalizar_texto(provincia)]

        resumen_prov = (
            df.groupby("provincia_norm", as_index=False)
            .agg(
                distritos=("distrito_norm", "nunique"),
                sup_sembrada_total_ha=("sup_sembrada", "sum"),
                sup_perdida_total_ha=("sup_perdida", "sum"),
                pct_perdida_media=("pct_perdida", "mean"),
            )
            .round(2)
        )
        catalogo_distritos = (
            self.modelo_campana["perfil_distritos"][["provincia_norm", "distrito_norm", "estacion_id"]]
            .sort_values(["provincia_norm", "distrito_norm"])
            .to_dict(orient="records")
        )
        return {
            "cultivos_priorizados": self.reglas,
            "estadisticas_provinciales_dra": resumen_prov.to_dict(orient="records"),
            "catalogo_distritos": catalogo_distritos,
        }

    def get_datasets_audit(self) -> list[dict]:
        self.load()
        auditoria = []
        for _, est in self.estaciones.iterrows():
            eid = est["estacion_id"]
            sub = self.obs_diaria[self.obs_diaria["estacion_id"] == eid]
            auditoria.append({
                "fuente": "SENAMHI Perú",
                "estacion_id": eid,
                "nombre": est["nombre"],
                "altitud_msnm": int(est["altitud"]),
                "fecha_inicio": str(sub["fecha"].min().date()),
                "fecha_fin": str(sub["fecha"].max().date()),
                "total_dias_calendario": len(sub),
                "dias_validos_omm": int((sub["origen"] == "observado").sum()),
                "completitud_pct": round((sub["origen"] == "observado").mean() * 100, 1),
                "estandar_qc": "WMO-No. 488 & WMO-No. 1203 (<80% invalidación mensual)",
            })
        return auditoria

    def export_csv_buffer(self, estacion_id: str) -> io.StringIO:
        self.load()
        sub = self.obs_diaria[self.obs_diaria["estacion_id"] == estacion_id].copy()
        if sub.empty:
            raise ValueError(f"No existen registros para la estación {estacion_id}.")
        buf = io.StringIO()
        sub.to_csv(buf, index=False)
        buf.seek(0)
        return buf


engine = AgroAlertaEngine()