export const climateDemo = {
  label: 'DEMO / DATOS SIMULADOS',
  source: 'Valores ilustrativos; no son observaciones ni pronósticos reales.',
  readings: [
    { day: 'Lun', temperature: 15, precipitation: 8, humidity: 72 },
    { day: 'Mar', temperature: 16, precipitation: 12, humidity: 69 },
    { day: 'Mié', temperature: 14, precipitation: 18, humidity: 78 },
    { day: 'Jue', temperature: 13, precipitation: 10, humidity: 81 },
    { day: 'Vie', temperature: 17, precipitation: 6, humidity: 66 },
    { day: 'Sáb', temperature: 18, precipitation: 4, humidity: 62 },
    { day: 'Dom', temperature: 16, precipitation: 9, humidity: 70 },
  ],
  indicators: [
    { label: 'Temperatura media', value: '16.4 °C', detail: 'Rango simulado: 13–18 °C' },
    { label: 'Precipitación acumulada', value: '67 mm', detail: 'Acumulado ilustrativo semanal' },
    { label: 'Humedad relativa', value: '71 %', detail: 'Promedio simulado' },
    { label: 'Estaciones activas', value: '—', detail: 'Sin conexión a estaciones reales' },
  ],
}
