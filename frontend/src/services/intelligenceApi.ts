import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1",
  timeout: 20000,
});

export interface HorizonteHelada {
  probabilidad_helada_pct: number;
  tmin_estimada_c: number;
  nivel_riesgo: "BAJO" | "MODERADO" | "ALTO";
  modelo: string;
}

export interface PrediccionIntegralResponse {
  ubicacion: {
    provincia: string;
    distrito: string;
    estacion_referencia: string;
    altitud_msnm: number;
    fecha_base: string;
    modo_simulacion?: boolean;
  };
  pronostico_heladas: {
    "+1d": HorizonteHelada;
    "+2d": HorizonteHelada;
    "+3d": HorizonteHelada;
  };
  riesgo_campana: {
    campana_evaluada: string;
    probabilidad_perdida_pct: number;
    nivel_riesgo: "BAJO" | "MODERADO" | "ALTO";
    indicadores_fenologicos: {
      dias_helada_sep_abr: number;
      tmin_absoluta_c: number;
      dias_secos_consecutivos: number;
      spi3_minimo: number;
    };
  };
  recomendaciones: {
    cultivo: string;
    etapas_criticas: string[];
    umbral_helada_c: number;
    acciones: Array<{ amenaza: string; recomendacion: string }>;
  };
}

export const intelligenceApi = {
  getHealth: () => api.get("/health").then((r) => r.data),
  getDashboard: () => api.get("/dashboard").then((r) => r.data),
  getMonitoreo: (estacionId: string, dias = 30) =>
    api.get(`/monitoreo/${estacionId}`, { params: { dias } }).then((r) => r.data),
  getAlertas: () => api.get("/alertas").then((r) => r.data.alertas),
  getMapa: () => api.get("/mapa").then((r) => r.data),
  getPrediccionIntegral: (params: {
    distrito: string;
    cultivo: string;
    tmin_simulada?: number;
    hr_simulada?: number;
  }) =>
    api
      .get<PrediccionIntegralResponse>("/prediccion/integral", { params })
      .then((r) => r.data),
  getMetricasModelos: () => api.get("/prediccion/metricas").then((r) => r.data),
  getGestionAgricola: (provincia?: string) =>
    api.get("/gestion-agricola", { params: { provincia } }).then((r) => r.data),
  getDatasets: () => api.get("/datasets").then((r) => r.data.datasets),
  getUrlExportarCsv: (estacionId: string) =>
    `${api.defaults.baseURL}/reportes/exportar?estacion_id=${estacionId}`,
  getSyncStatus: () => api.get("/sync-status").then((r) => r.data),
  triggerSync: () => api.post("/sync").then((r) => r.data),
};