import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Database,
  Loader2,
  MapPin,
  Radio,
  ShieldCheck,
  TriangleAlert,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { MetricCard, PageHeader, Panel, StatusBadge } from '../components/ui'
import { intelligenceApi } from '../services/intelligenceApi'

type DashboardData = {
  kpis: {
    estaciones_monitoreadas: number
    distritos_cubiertos: number
    registros_observados_omm: number
    completitud_global_pct: number
    alertas_activas_count: number
    precision_modelo_24h_auc: number
  }
  serie_regional_14d: Array<{
    fecha: string
    tmin_c: number
    tmax_c: number
    pp_mm: number
  }>
  ultimas_alertas: Array<{
    estacion_id: string
    estacion_nombre: string
    provincia: string
    distrito: string
    altitud_msnm: number
    fecha_emision: string
    fenomeno: string
    probabilidad_24h_pct: number
    tmin_pronosticada_24h_c: number
    nivel_riesgo: 'BAJO' | 'MODERADO' | 'ALTO'
  }>
}

const axisTick = { fontSize: 12, fill: '#4B5563', fontWeight: 500 }
const tooltipStyle = {
  border: '1px solid #E5E7EB',
  borderRadius: '12px',
  boxShadow: '0 12px 24px -8px rgb(17 24 39 / 0.18)',
  padding: '10px 12px',
}

function getBadgeStatus(nivel: string): 'success' | 'watch' | 'danger' {
  if (nivel === 'ALTO') return 'danger'
  if (nivel === 'MODERADO') return 'watch'
  return 'success'
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    intelligenceApi
      .getDashboard()
      .then((res) => setData(res))
      .finally(() => setLoading(false))
  }, [])

  if (loading || !data) {
    return (
      <div className="space-y-6">
        <PageHeader
          eyebrow="Panel general"
          title="Resumen agroclimático"
          description="Conectando con estaciones SENAMHI y modelos predictivos de Ayacucho..."
        />
        <Panel title="Cargando indicadores regionales..." subtitle="Consultando series validadas OMM">
          <div className="flex items-center justify-center py-14 text-secondary">
            <Loader2 className="mr-2 h-5 w-5 animate-spin text-primary" />
            Sincronizando telemetría y pronósticos de heladas...
          </div>
        </Panel>
      </div>
    )
  }

  const { kpis, serie_regional_14d = [], ultimas_alertas = [] } = data
  const ultimaFecha = serie_regional_14d.at(-1)?.fecha ?? 'Actualizado'
  const estacionesCount = kpis?.estaciones_monitoreadas ?? 0
  const distritosCount = kpis?.distritos_cubiertos ?? 0
  const completitudPct = kpis?.completitud_global_pct ?? 0
  const registrosOmm = kpis?.registros_observados_omm ?? 0
  const alertasActivas = kpis?.alertas_activas_count ?? 0
  const precisionAuc = kpis?.precision_modelo_24h_auc ?? 0

  const cards = [
    {
      label: 'Estaciones SENAMHI',
      value: `${estacionesCount} est.`,
      detail: `Cobertura en ${distritosCount} distritos agrícolas`,
      icon: Radio,
      variable: 'primary' as const,
    },
    {
      label: 'Completitud OMM',
      value: `${completitudPct} %`,
      detail: `${registrosOmm.toLocaleString('es-PE')} registros diarios válidos`,
      icon: Database,
      variable: 'humidity' as const,
    },
    {
      label: 'Alertas Helada (+24h)',
      value: `${alertasActivas} act.`,
      detail: 'Estaciones con riesgo moderado o alto',
      icon: TriangleAlert,
      variable: alertasActivas > 0 ? ('watch' as const) : ('primary' as const),
    },
    {
      label: 'Precisión Modelo +24h',
      value: `${(precisionAuc * 100).toFixed(1)} %`,
      detail: 'ROC-AUC Extra Trees Calibrado',
      icon: ShieldCheck,
      variable: 'temperature' as const,
    },
  ]

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Panel general · Ayacucho"
        title="Resumen agroclimático"
        description="Monitoreo regional consolidado con control de calidad WMO-No. 488 y alerta temprana de heladas."
        updatedAt={`SENAMHI (${ultimaFecha})`}
      />

      <section aria-label="Indicadores principales" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map(({ label, value, detail, icon, variable }) => (
          <MetricCard key={label} label={label} value={value} detail={detail} icon={icon} variable={variable} />
        ))}
      </section>

      <section className="grid gap-5 xl:grid-cols-12">
        <Panel
          title="Comportamiento térmico regional (últimos 14 días)"
          subtitle="Promedio diario de temperatura máxima y mínima en las 5 estaciones de Ayacucho (°C)"
          className="data-panel data-panel-temperature xl:col-span-8"
          action={
            <Link
              to="/clima"
              className="inline-flex items-center gap-1.5 rounded-control border border-border bg-surface px-3 py-1.5 text-xs font-semibold text-primary transition hover:bg-app"
            >
              Ver detalle por estación
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          }
        >
          <div
            className="data-plot-frame h-72 min-w-0 overflow-hidden rounded-panel border border-temperature/40 bg-gradient-to-br from-orange-50/90 via-surface to-surface p-3 shadow-panel sm:h-80 sm:p-4"
            role="img"
            aria-label="Gráfico regional de temperatura máxima y mínima de los últimos 14 días"
          >
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={serie_regional_14d} margin={{ top: 12, right: 12, left: -16, bottom: 0 }}>
                <defs>
                  <linearGradient id="dashboard-tmax" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="var(--chart-temperature)" stopOpacity={0.24} />
                    <stop offset="95%" stopColor="var(--chart-temperature)" stopOpacity={0.01} />
                  </linearGradient>
                  <linearGradient id="dashboard-tmin" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0284C7" stopOpacity={0.2} />
                    <stop offset="95%" stopColor="#0284C7" stopOpacity={0.01} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="2 4" vertical={false} />
                <XAxis
                  dataKey="fecha"
                  axisLine={false}
                  tickLine={false}
                  tick={axisTick}
                  tickFormatter={(val: string) => val.slice(5)}
                />
                <YAxis unit="°" axisLine={false} tickLine={false} tick={axisTick} domain={['auto', 'auto']} />
                <Tooltip
                  contentStyle={tooltipStyle}
                  labelStyle={{ color: '#6B7280', fontSize: 12, marginBottom: 4 }}
                  formatter={(value, name) => [`${value ?? ''} °C`, String(name ?? '')]}
                />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Area
                  type="monotone"
                  dataKey="tmax_c"
                  name="Tmax Promedio"
                  stroke="var(--chart-temperature)"
                  strokeWidth={2.5}
                  fill="url(#dashboard-tmax)"
                />
                <Area
                  type="monotone"
                  dataKey="tmin_c"
                  name="Tmin Promedio"
                  stroke="#0284C7"
                  strokeWidth={2.5}
                  fill="url(#dashboard-tmin)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel
          title="Vigilancia de heladas (+24h)"
          subtitle="Probabilidad calibrada por estación meteorológica"
          className="data-panel data-panel-alert xl:col-span-4"
          action={
            <Link to="/alertas" className="text-xs font-semibold text-primary hover:underline">
              Ver boletín
            </Link>
          }
        >
          <div className="space-y-2.5">
            {ultimas_alertas.map((al) => (
              <div
                key={al.estacion_id}
                className="flex items-center justify-between gap-2 rounded-control border border-border bg-app px-3.5 py-2.5 shadow-panel"
              >
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-content">{al.estacion_nombre}</p>
                  <p className="text-xs text-muted">
                    {al.provincia} · Tmin est. {al.tmin_pronosticada_24h_c} °C
                  </p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <span className="text-xs font-bold tabular-nums text-content">{al.probabilidad_24h_pct}%</span>
                  <StatusBadge status={getBadgeStatus(al.nivel_riesgo)}>{al.nivel_riesgo}</StatusBadge>
                </div>
              </div>
            ))}
          </div>
        </Panel>
      </section>

      <section className="grid gap-5 xl:grid-cols-12">
        <Panel
          title="Cobertura de estaciones meteorológicas"
          subtitle="Red estratégica altitudinal de Ayacucho (2 450 – 3 780 m s. n. m.)"
          className="data-panel data-panel-map xl:col-span-7"
          action={
            <Link to="/mapa" className="text-xs font-semibold text-primary hover:underline">
              Explorar distritos
            </Link>
          }
        >
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {ultimas_alertas.map((est) => (
              <div key={est.estacion_id} className="rounded-control border border-border bg-app p-3.5 shadow-panel">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-bold text-primary">{est.estacion_id}</span>
                  <span className="text-muted">{est.altitud_msnm} m</span>
                </div>
                <p className="mt-1 text-sm font-bold text-content">{est.estacion_nombre}</p>
                <p className="mt-0.5 flex items-center gap-1 text-xs text-secondary">
                  <MapPin className="h-3.5 w-3.5 text-primary" />
                  {est.distrito}, {est.provincia}
                </p>
              </div>
            ))}
          </div>
        </Panel>

        <Panel
          title="Estado de modelos y canalizaciones"
          subtitle="Componentes activos en producción"
          className="data-panel data-panel-activity xl:col-span-5"
        >
          <ol className="relative space-y-4 before:absolute before:bottom-2 before:left-3.5 before:top-2 before:w-px before:bg-border">
            {[
              [
                'Control de calidad OMM activo',
                'Validación física WMO-No. 488 e índices mensuales WMO-No. 1203',
                'Operativo',
              ],
              [
                'Pronóstico multi-horizonte (+1d/+2d/+3d)',
                'Extra Trees Calibrado con variables psicrométricas FAO-56',
                'AUC 0.956',
              ],
              [
                'Riesgo de campaña distrital (Sep-Abr)',
                'Random Forest validado bajo esquema Leave-One-Campaign-Out',
                '103 distritos',
              ],
            ].map(([title, detail, badge], index) => (
              <li key={title} className="relative flex gap-3">
                <span className="z-10 mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-badge border-2 border-surface bg-primary-soft text-[11px] font-bold text-primary shadow-sm">
                  {index + 1}
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold text-content">{title}</p>
                  <p className="mt-0.5 text-xs text-muted">{detail}</p>
                </div>
                <span className="whitespace-nowrap rounded-badge bg-app px-2 py-1 text-xs font-semibold text-secondary">
                  {badge}
                </span>
              </li>
            ))}
          </ol>
        </Panel>
      </section>
    </div>
  )
}