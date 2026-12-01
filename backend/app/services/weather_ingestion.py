import asyncio
import logging
import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

import httpx
import pandas as pd
from bs4 import BeautifulSoup
from sqlalchemy import create_engine, text

logger = logging.getLogger("agroalerta.ingestion")

LIMA_TZ = ZoneInfo("America/Lima")
ARTIFACTS_DIR = Path(os.getenv("ARTIFACTS_DIR", "/intelligence/artifacts"))


def get_sync_db_url() -> str:
    raw_db_url = os.getenv("DATABASE_URL", "postgresql+psycopg://agroalerta:agroalerta@db:5432/agroalerta")
    if raw_db_url.startswith("postgres://"):
        raw_db_url = raw_db_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif raw_db_url.startswith("postgresql://"):
        raw_db_url = raw_db_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return raw_db_url
engine = create_engine(get_sync_db_url(), pool_pre_ping=True)


def init_db_and_seed() -> Dict[str, Any]:
    """Crea las tablas de observaciones e ingesta en PostgreSQL y carga el histórico inicial si está vacío."""
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS agro_obs_diaria (
                    estacion_id VARCHAR(16) NOT NULL,
                    fecha DATE NOT NULL,
                    tmin_c DOUBLE PRECISION,
                    tmax_c DOUBLE PRECISION,
                    pp_mm DOUBLE PRECISION DEFAULT 0.0,
                    hr_pct DOUBLE PRECISION,
                    fuente VARCHAR(64) DEFAULT 'SENAMHI_HISTORICO',
                    qc_valido BOOLEAN DEFAULT TRUE,
                    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (estacion_id, fecha)
                );
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS agro_ingesta_logs (
                    id SERIAL PRIMARY KEY,
                    ejecutado_en TIMESTAMP NOT NULL,
                    motivo VARCHAR(32) NOT NULL,
                    registros_insertados INTEGER NOT NULL,
                    fuentes_usadas VARCHAR(128) NOT NULL,
                    detalle TEXT
                );
                """
            )
        )

        count = conn.execute(text("SELECT COUNT(*) FROM agro_obs_diaria")).scalar() or 0
        if count == 0:
            parquet_path = ARTIFACTS_DIR / "obs_diaria.parquet"
            if parquet_path.exists():
                df = pd.read_parquet(parquet_path)
                df["estacion_id"] = df["estacion_id"].astype(str).str.zfill(6)
                df["fecha"] = pd.to_datetime(df["fecha"]).dt.date
                df["fuente"] = "SENAMHI_HISTORICO"
                df["qc_valido"] = True
                df["actualizado_en"] = datetime.now(LIMA_TZ).replace(tzinfo=None)

                cols = ["estacion_id", "fecha", "tmin_c", "tmax_c", "pp_mm", "hr_pct", "fuente", "qc_valido", "actualizado_en"]
                for col in cols:
                    if col not in df.columns:
                        df[col] = None

                df[cols].to_sql("agro_obs_diaria", conn, if_exists="append", index=False, method="multi", chunksize=1000)
                logger.info("Base PostgreSQL inicializada con %d registros históricos desde parquet.", len(df))
                return {"seeded": True, "rows": len(df)}

    return {"seeded": False, "rows": 0}


def validar_registro_wmo488(tmin: Optional[float], tmax: Optional[float], pp: Optional[float], hr: Optional[float]) -> bool:
    """Control de calidad físico WMO-No. 488 para estaciones altoandinas de Ayacucho."""
    if tmin is None or tmax is None:
        return False
    if not (-22.0 <= tmin <= 26.0):
        return False
    if not (-5.0 <= tmax <= 38.0):
        return False
    if tmin >= tmax:
        return False
    if pp is not None and not (0.0 <= pp <= 250.0):
        return False
    if hr is not None and not (5.0 <= hr <= 100.0):
        return False
    return True


def _parse_float_senamhi(val: str) -> Optional[float]:
    clean = val.strip().upper()
    if clean in ("", "S/D", "SD", "-", "NONE", "NULL"):
        return None
    if clean == "T":
        return 0.0
    clean = re.sub(r"[^0-9.\-]", "", clean)
    try:
        return float(clean)
    except ValueError:
        return None


async def fetch_senamhi_station(client: httpx.AsyncClient, estacion_id: str, year_month: str) -> List[Dict[str, Any]]:
    """Consulta la tabla hidrometeorológica pública de SENAMHI para una estación y mes (YYYYMM)."""
    url = "https://www.senamhi.gob.pe/mapas/mapa-estaciones-2/_dato_esta_tipo02.php"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AgroAlerta-Ayacucho/1.0",
        "Referer": "https://www.senamhi.gob.pe/mapas/mapa-estaciones-2/",
    }
    records: List[Dict[str, Any]] = []

    for estado in ("AUTOMATICA", "REAL", "DIFERIDA"):
        try:
            resp = await client.get(
                url,
                params={"estaciones": estacion_id, "CBOFiltro": year_month, "t_e": "M", "estado": estado},
                headers=headers,
                timeout=10.0,
            )
            if resp.status_code != 200 or len(resp.text) < 200:
                continue

            soup = BeautifulSoup(resp.text, "html.parser")
            rows = soup.find_all("tr")
            for tr in rows:
                cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
                if len(cells) < 4:
                    continue
                fecha_match = re.match(r"^(\d{4}-\d{2}-\d{2})$", cells[0])
                if not fecha_match:
                    continue

                fecha_obs = datetime.strptime(fecha_match.group(1), "%Y-%m-%d").date()
                tmax = _parse_float_senamhi(cells[1])
                tmin = _parse_float_senamhi(cells[2])
                hr = _parse_float_senamhi(cells[3]) if len(cells) > 3 else None
                pp = _parse_float_senamhi(cells[4]) if len(cells) > 4 else 0.0

                if validar_registro_wmo488(tmin, tmax, pp, hr):
                    records.append(
                        {
                            "estacion_id": estacion_id,
                            "fecha": fecha_obs,
                            "tmin_c": round(float(tmin), 2),
                            "tmax_c": round(float(tmax), 2),
                            "pp_mm": round(float(pp or 0.0), 2),
                            "hr_pct": round(float(hr), 1) if hr is not None else None,
                            "fuente": "SENAMHI_PORTAL",
                        }
                    )
            if records:
                break
        except Exception as exc:
            logger.debug("SENAMHI (%s, %s) no disponible: %s", estacion_id, estado, exc)

    return records


async def fetch_open_meteo_station(
    client: httpx.AsyncClient,
    estacion_id: str,
    lat: float,
    lon: float,
    start_date: date,
    end_date: date,
) -> List[Dict[str, Any]]:
    """Respaldo satelital/reanalysis por coordenadas (Open-Meteo) cuando SENAMHI no responde o tiene vacíos."""
    if start_date > end_date:
        return []

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
        "timezone": "America/Lima",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    }
    records: List[Dict[str, Any]] = []
    try:
        resp = await client.get(url, params=params, timeout=12.0)
        resp.raise_for_status()
        payload = resp.json().get("daily", {})
        fechas = payload.get("time", [])
        tmaxs = payload.get("temperature_2m_max", [])
        tmins = payload.get("temperature_2m_min", [])
        pps = payload.get("precipitation_sum", [])
        hrs = payload.get("relative_humidity_2m_mean", [])

        for i, f_str in enumerate(fechas):
            fecha_obs = datetime.strptime(f_str, "%Y-%m-%d").date()
            tmax = float(tmaxs[i]) if tmaxs[i] is not None else None
            tmin = float(tmins[i]) if tmins[i] is not None else None
            pp = float(pps[i]) if pps[i] is not None else 0.0
            hr = float(hrs[i]) if hrs[i] is not None else None

            if validar_registro_wmo488(tmin, tmax, pp, hr):
                records.append(
                    {
                        "estacion_id": estacion_id,
                        "fecha": fecha_obs,
                        "tmin_c": round(tmin, 2),
                        "tmax_c": round(tmax, 2),
                        "pp_mm": round(pp, 2),
                        "hr_pct": round(hr, 1) if hr is not None else None,
                        "fuente": "OPEN_METEO_RESPALDO",
                    }
                )
    except Exception as exc:
        logger.warning("Error en respaldo Open-Meteo para estación %s: %s", estacion_id, exc)

    return records


async def sync_all_stations(motivo: str = "SCHEDULER_0730") -> Dict[str, Any]:
    """Sincroniza todas las estaciones SENAMHI de Ayacucho hasta el cierre sinóptico de ayer."""
    init_db_and_seed()

    estaciones_path = ARTIFACTS_DIR / "estaciones.parquet"
    df_est = pd.read_parquet(estaciones_path)
    df_est["estacion_id"] = df_est["estacion_id"].astype(str).str.zfill(6)

    ahora_lima = datetime.now(LIMA_TZ)
    fecha_cierre = ahora_lima.date() - timedelta(days=1)
    ym_actual = fecha_cierre.strftime("%Y%m")
    ym_previo = (fecha_cierre.replace(day=1) - timedelta(days=1)).strftime("%Y%m")

    total_upsert = 0
    fuentes_usadas = set()
    resumen_estaciones = []

    async with httpx.AsyncClient() as client:
        for _, row in df_est.iterrows():
            est_id = row["estacion_id"]
            lat = float(row["lat"])
            lon = float(row["lon"])

            with engine.connect() as conn:
                ultima_fecha = conn.execute(
                    text("SELECT MAX(fecha) FROM agro_obs_diaria WHERE estacion_id = :eid"),
                    {"eid": est_id},
                ).scalar()

            inicio_busqueda = (ultima_fecha + timedelta(days=1)) if ultima_fecha else (fecha_cierre - timedelta(days=7))
            if inicio_busqueda > fecha_cierre:
                inicio_busqueda = fecha_cierre - timedelta(days=2)

            # 1. Intentar fuente primaria SENAMHI
            registros_senamhi = await fetch_senamhi_station(client, est_id, ym_actual)
            if ym_previo != ym_actual:
                registros_senamhi.extend(await fetch_senamhi_station(client, est_id, ym_previo))

            mapa_registros: Dict[date, Dict[str, Any]] = {
                r["fecha"]: r for r in registros_senamhi if inicio_busqueda <= r["fecha"] <= fecha_cierre
            }

            # 2. Completar vacíos o caída de SENAMHI con respaldo Open-Meteo
            dias_esperados = (fecha_cierre - inicio_busqueda).days + 1
            if len(mapa_registros) < max(1, dias_esperados):
                registros_om = await fetch_open_meteo_station(client, est_id, lat, lon, inicio_busqueda, fecha_cierre)
                for r in registros_om:
                    if r["fecha"] not in mapa_registros:
                        mapa_registros[r["fecha"]] = r

            # 3. Upsert en PostgreSQL con marca de auditoría
            insertados_est = 0
            ahora_naive = ahora_lima.replace(tzinfo=None)
            with engine.begin() as conn:
                for reg in sorted(mapa_registros.values(), key=lambda x: x["fecha"]):
                    conn.execute(
                        text(
                            """
                            INSERT INTO agro_obs_diaria (estacion_id, fecha, tmin_c, tmax_c, pp_mm, hr_pct, fuente, qc_valido, actualizado_en)
                            VALUES (:estacion_id, :fecha, :tmin_c, :tmax_c, :pp_mm, :hr_pct, :fuente, TRUE, :actualizado_en)
                            ON CONFLICT (estacion_id, fecha) DO UPDATE SET
                                tmin_c = EXCLUDED.tmin_c,
                                tmax_c = EXCLUDED.tmax_c,
                                pp_mm = EXCLUDED.pp_mm,
                                hr_pct = EXCLUDED.hr_pct,
                                fuente = EXCLUDED.fuente,
                                qc_valido = TRUE,
                                actualizado_en = EXCLUDED.actualizado_en
                            WHERE agro_obs_diaria.fuente != 'SENAMHI_PORTAL' OR EXCLUDED.fuente = 'SENAMHI_PORTAL';
                            """
                        ),
                        {**reg, "actualizado_en": ahora_naive},
                    )
                    fuentes_usadas.add(reg["fuente"])
                    insertados_est += 1

            total_upsert += insertados_est
            resumen_estaciones.append(
                {
                    "estacion_id": est_id,
                    "nombre": row["nombre"],
                    "registros_procesados": insertados_est,
                    "hasta_fecha": fecha_cierre.isoformat(),
                }
            )

    fuentes_str = ", ".join(sorted(fuentes_usadas)) if fuentes_usadas else "SIN_CAMBIOS"
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO agro_ingesta_logs (ejecutado_en, motivo, registros_insertados, fuentes_usadas, detalle)
                VALUES (:ejecutado_en, :motivo, :registros_insertados, :fuentes_usadas, :detalle)
                """
            ),
            {
                "ejecutado_en": ahora_lima.replace(tzinfo=None),
                "motivo": motivo,
                "registros_insertados": total_upsert,
                "fuentes_usadas": fuentes_str,
                "detalle": f"Cierre sinóptico evaluado hasta {fecha_cierre.isoformat()}",
            },
        )

    # Recargar motor ML en memoria para reflejar los nuevos registros al instante
    from app.services.ml_engine import ml_engine

    ml_engine.reload_observations()

    return {
        "estado": "OK",
        "motivo": motivo,
        "ejecutado_en": ahora_lima.isoformat(),
        "fecha_cierre_sinoptico": fecha_cierre.isoformat(),
        "registros_procesados": total_upsert,
        "fuentes_utilizadas": list(sorted(fuentes_usadas)),
        "estaciones": resumen_estaciones,
    }


def get_sync_status() -> Dict[str, Any]:
    """Retorna el estado del scheduler diario (07:30 America/Lima) y el historial de ejecuciones."""
    ahora = datetime.now(LIMA_TZ)
    proxima = ahora.replace(hour=7, minute=30, second=0, microsecond=0)
    if proxima <= ahora:
        proxima += timedelta(days=1)

    logs = []
    try:
        with engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT ejecutado_en, motivo, registros_insertados, fuentes_usadas, detalle
                    FROM agro_ingesta_logs
                    ORDER BY id DESC
                    LIMIT 8
                    """
                )
            ).fetchall()
            for r in rows:
                logs.append(
                    {
                        "ejecutado_en": r[0].strftime("%Y-%m-%d %H:%M:%S"),
                        "motivo": r[1],
                        "registros_insertados": r[2],
                        "fuentes_usadas": r[3],
                        "detalle": r[4],
                    }
                )
    except Exception:
        pass

    return {
        "scheduler_activo": True,
        "hora_programada": "07:30 America/Lima",
        "proxima_ejecucion": proxima.strftime("%Y-%m-%d %H:%M:%S"),
        "ultimas_ejecuciones": logs,
    }


async def daily_scheduler_loop() -> None:
    """Bucle asíncrono que ejecuta la ingesta automáticamente cada día a las 07:30 a. m. (America/Lima)."""
    while True:
        ahora = datetime.now(LIMA_TZ)
        objetivo = ahora.replace(hour=7, minute=30, second=0, microsecond=0)
        if objetivo <= ahora:
            objetivo += timedelta(days=1)

        espera_segundos = (objetivo - ahora).total_seconds()
        logger.info("Próxima sincronización automática SENAMHI/Open-Meteo programada para %s (en %.0f s).", objetivo, espera_segundos)
        await asyncio.sleep(espera_segundos)

        try:
            logger.info("Iniciando tarea automática diaria 07:30 a. m. (America/Lima)...")
            resultado = await sync_all_stations(motivo="SCHEDULER_0730")
            logger.info("Tarea automática completada: %s", resultado)
        except Exception as exc:
            logger.exception("Fallo en tarea automática diaria: %s", exc)