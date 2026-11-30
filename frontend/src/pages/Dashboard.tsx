import { CloudRain, Droplets, Map, Thermometer, TriangleAlert } from 'lucide-react'
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { ChartActions, DemoNotice, EmptyState, MetricCard, PageHeader, Panel, StatusBadge } from '../components/ui'

const weatherData = [
  { day: 'Lun', temperatura: 15, lluvia: 8 },
  { day: 'Mar', temperatura: 16, lluvia: 12 },
  { day: 'Mié', temperatura: 14, lluvia: 18 },
  { day: 'Jue', temperatura: 13, lluvia: 10 },
  { day: 'Vie', temperatura: 17, lluvia: 6 },
  { day: 'Sáb', temperatura: 18, lluvia: 4 },
  { day: 'Dom', temperatura: 16, lluvia: 9 },
]

const kpis = [
  { label: 'Temperatura', value: '16.4 °C', detail: 'Dato demostrativo', icon: Thermometer, variable: 'temperature' as const },
  { label: 'Precipitación', value: '9.6 mm', detail: 'Dato demostrativo', icon: CloudRain, variable: 'precipitation' as const },
  { label: 'Humedad relativa', value: '68 %', detail: 'Dato demostrativo', icon: Droplets, variable: 'humidity' as const },
  { label: 'Alertas activas', value: '03', detail: 'Datos simulados', icon: TriangleAlert, variable: 'watch' as const },
]

const activity = [
  ['Infraestructura preparada', 'Backend disponible', 'Ahora'],
  ['Conexión configurada', 'Cliente API inicializado', 'Hace 5 min'],
  ['Entorno iniciado', 'Dashboard demostrativo creado', 'Hoy'],
]

export default function Dashboard() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Panel general"
        title="Resumen agroclimático"
        description="Vista regional de las condiciones y herramientas de monitoreo para Ayacucho."
        updatedAt="Sin fuente conectada"
      />

      <DemoNotice>
        Los indicadores y eventos de esta vista son simulados; no representan mediciones ni alertas oficiales.
      </DemoNotice>

      <section aria-label="Indicadores principales" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map(({ label, value, detail, icon, variable }) => (
          <MetricCard key={label} label={label} value={value} detail={detail} icon={icon} variable={variable} />
        ))}
      </section>

      <section className="grid gap-5 xl:grid-cols-12">
        <Panel
          title="Tendencia climática semanal"
          subtitle="Serie demostrativa · temperatura media (°C)"
          action={<ChartActions />}
          className="xl:col-span-8"
        >
          <div className="h-72 min-w-0" role="img" aria-label="Gráfico demostrativo de temperatura durante siete días">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={weatherData} margin={{ top: 8, right: 12, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="dashboard-temperature" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="var(--chart-temperature)" stopOpacity={0.18} />
                    <stop offset="95%" stopColor="var(--chart-temperature)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="2 4" vertical={false} />
                <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: 'var(--chart-muted)' }} />
                <YAxis unit="°" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: 'var(--chart-muted)' }} domain={['dataMin - 2', 'dataMax + 2']} />
                <Tooltip formatter={(value) => [`${value} °C`, 'Temperatura DEMO']} />
                <Area type="monotone" dataKey="temperatura" name="Temperatura DEMO" stroke="var(--chart-temperature)" strokeWidth={2.5} fill="url(#dashboard-temperature)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel title="Alertas vigentes" subtitle="Avisos de demostración" className="xl:col-span-4">
          <div className="rounded-control border border-alert/20 bg-alert-soft/40 p-4 shadow-panel">
            <div className="flex items-center justify-between gap-3">
              <StatusBadge status="alert">Ejemplo DEMO</StatusBadge>
              <span className="text-xs text-muted">Simulado</span>
            </div>
            <div className="mt-4 flex items-start gap-3">
              <span className="rounded-control bg-alert-soft p-2 text-alert">
                <TriangleAlert aria-hidden="true" className="h-5 w-5" strokeWidth={1.8} />
              </span>
              <div>
                <h3 className="text-sm font-semibold text-content">Lluvia intensa en las próximas horas</h3>
                <p className="mt-1 text-sm leading-5 text-secondary">
                  Ejemplo de interfaz; no corresponde a un aviso oficial.
                </p>
              </div>
            </div>
          </div>
          <div className="mt-4 border-t border-border pt-4">
            <p className="text-xs font-medium text-secondary">Niveles de alerta</p>
            <div className="mt-3 flex flex-wrap gap-2">
              <StatusBadge status="success">Normal</StatusBadge>
              <StatusBadge status="watch">Vigilancia</StatusBadge>
              <StatusBadge status="alert">Alerta</StatusBadge>
              <StatusBadge status="danger">Peligro</StatusBadge>
            </div>
          </div>
        </Panel>
      </section>

      <section className="grid gap-5 xl:grid-cols-12">
        <Panel title="Cobertura territorial" subtitle="Mapa disponible cuando se conecten capas geográficas" className="xl:col-span-7">
          <EmptyState
            icon={Map}
            title="Sin capas cartográficas"
            description="Todavía no hay información geoespacial cargada para mostrar estaciones, zonas agrícolas o límites distritales."
            className="min-h-56"
          />
        </Panel>

        <Panel title="Actividad reciente" subtitle="Eventos locales del sistema" className="xl:col-span-5">
          <ol className="space-y-5">
            {activity.map(([title, detail, time], index) => (
              <li key={title} className="flex gap-3">
                <span className={`mt-1 flex h-6 w-6 shrink-0 items-center justify-center rounded-badge text-[10px] font-semibold ${index === 0 ? 'bg-primary-soft text-primary' : 'bg-app text-muted'}`}>
                  {index + 1}
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium text-content">{title}</p>
                  <p className="mt-0.5 text-xs text-muted">{detail}</p>
                </div>
                <time className="whitespace-nowrap pt-0.5 text-xs text-muted">{time}</time>
              </li>
            ))}
          </ol>
        </Panel>
      </section>
    </div>
  )
}
