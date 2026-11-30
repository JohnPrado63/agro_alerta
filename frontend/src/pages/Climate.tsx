import { CloudRain, Droplets, Gauge, Thermometer, Wind } from 'lucide-react'
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { ChartActions, DemoNotice, EmptyState, MetricCard, PageHeader, Panel } from '../components/ui'
import { climateDemo } from '../data/climateDemo'

const icons = [Thermometer, CloudRain, Droplets, Gauge]
const variables = ['temperature', 'precipitation', 'humidity', 'primary'] as const

const chartMargin = { top: 8, right: 12, left: -20, bottom: 0 }
const axisTick = { fontSize: 13, fill: '#4B5563', fontWeight: 500 }
const tooltipStyle = {
  border: '1px solid #E5E7EB',
  borderRadius: '12px',
  boxShadow: '0 12px 24px -8px rgb(17 24 39 / 0.18)',
  padding: '10px 12px',
}

function ChartFrame({ children, label, tone }: { children: React.ReactNode; label: string; tone: string }) {
  return (
    <div className={`climate-plot-frame h-72 min-w-0 overflow-hidden rounded-panel border p-3 shadow-panel sm:h-80 sm:p-4 ${tone}`} role="img" aria-label={label}>
      <ResponsiveContainer width="100%" height="100%">{children}</ResponsiveContainer>
    </div>
  )
}

export default function Climate() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Monitoreo"
        title="Monitoreo climático"
        description="Condiciones y tendencias climáticas para la región de Ayacucho."
        updatedAt="Sin fuente conectada"
      />

      <DemoNotice>{climateDemo.source}</DemoNotice>

      <section aria-label="Indicadores climáticos" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {climateDemo.indicators.map(({ label, value, detail }, index) => {
          const Icon = icons[index]
          return (
            <MetricCard
              key={label}
              label={label}
              value={value}
              detail={detail}
              icon={Icon}
              variable={variables[index]}
            />
          )
        })}
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <Panel title="Temperatura" subtitle="Serie semanal · °C" action={<ChartActions />} className="climate-chart-panel climate-chart-panel-temperature">
          <ChartFrame
            label="Gráfico demostrativo de temperatura durante siete días"
            tone="border-temperature/40 bg-gradient-to-br from-orange-50/90 via-surface to-surface"
          >
            <AreaChart data={climateDemo.readings} margin={chartMargin}>
              <defs>
                <linearGradient id="climate-temperature" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="var(--chart-temperature)" stopOpacity={0.2} />
                  <stop offset="95%" stopColor="var(--chart-temperature)" stopOpacity={0.01} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="2 4" vertical={false} />
              <XAxis dataKey="day" axisLine={false} tickLine={false} tick={axisTick} />
              <YAxis unit="°" axisLine={false} tickLine={false} tick={axisTick} domain={['dataMin - 2', 'dataMax + 2']} />
              <Tooltip
                cursor={{ stroke: 'var(--chart-temperature)', strokeDasharray: '4 4', strokeOpacity: 0.35 }}
                contentStyle={tooltipStyle}
                labelStyle={{ color: '#6B7280', fontSize: 11, marginBottom: 4 }}
                itemStyle={{ color: '#111827', fontSize: 13, fontWeight: 600 }}
                formatter={(value) => [`${value} °C`, 'Temperatura DEMO']}
              />
              <Area
                type="monotone"
                dataKey="temperature"
                name="Temperatura DEMO"
                stroke="var(--chart-temperature)"
                strokeWidth={2.5}
                fill="url(#climate-temperature)"
                activeDot={{ r: 5, fill: '#FFFFFF', stroke: 'var(--chart-temperature)', strokeWidth: 2 }}
                dot={{ r: 3, fill: '#FFFFFF', stroke: 'var(--chart-temperature)', strokeWidth: 2 }}
              />
            </AreaChart>
          </ChartFrame>
        </Panel>

        <Panel title="Precipitación" subtitle="Valores por día · mm" action={<ChartActions />} className="climate-chart-panel climate-chart-panel-precipitation">
          <ChartFrame
            label="Gráfico demostrativo de precipitación durante siete días"
            tone="border-precipitation/40 bg-gradient-to-br from-blue-50/90 via-surface to-surface"
          >
            <BarChart data={climateDemo.readings} margin={chartMargin}>
              <defs>
                <linearGradient id="climate-precipitation" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#60A5FA" />
                  <stop offset="100%" stopColor="var(--chart-precipitation)" />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="2 4" vertical={false} />
              <XAxis dataKey="day" axisLine={false} tickLine={false} tick={axisTick} />
              <YAxis unit=" mm" axisLine={false} tickLine={false} tick={axisTick} />
              <Tooltip
                cursor={{ fill: 'var(--chart-precipitation)', opacity: 0.06 }}
                contentStyle={tooltipStyle}
                labelStyle={{ color: '#6B7280', fontSize: 11, marginBottom: 4 }}
                itemStyle={{ color: '#111827', fontSize: 13, fontWeight: 600 }}
                formatter={(value) => [`${value} mm`, 'Precipitación DEMO']}
              />
              <Bar
                dataKey="precipitation"
                name="Precipitación DEMO"
                fill="url(#climate-precipitation)"
                radius={[6, 6, 0, 0]}
                maxBarSize={28}
              />
            </BarChart>
          </ChartFrame>
        </Panel>

        <Panel title="Humedad relativa" subtitle="Serie semanal · %" action={<ChartActions />} className="climate-chart-panel climate-chart-panel-humidity">
          <ChartFrame
            label="Gráfico demostrativo de humedad relativa durante siete días"
            tone="border-humidity/40 bg-gradient-to-br from-teal-50/90 via-surface to-surface"
          >
            <AreaChart data={climateDemo.readings} margin={chartMargin}>
              <defs>
                <linearGradient id="climate-humidity" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="var(--chart-humidity)" stopOpacity={0.16} />
                  <stop offset="95%" stopColor="var(--chart-humidity)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="2 4" vertical={false} />
              <XAxis dataKey="day" axisLine={false} tickLine={false} tick={axisTick} />
              <YAxis unit="%" axisLine={false} tickLine={false} tick={axisTick} domain={['dataMin - 5', 'dataMax + 5']} />
              <Tooltip contentStyle={tooltipStyle} formatter={(value) => [`${value} %`, 'Humedad DEMO']} />
              <Area type="monotone" dataKey="humidity" name="Humedad DEMO" stroke="var(--chart-humidity)" strokeWidth={2.5} fill="url(#climate-humidity)" />
            </AreaChart>
          </ChartFrame>
        </Panel>

        <Panel title="Viento" subtitle="Velocidad y dirección">
          <EmptyState
            icon={Wind}
            title="Sin datos de viento"
            description="No hay mediciones de viento disponibles. El gráfico se habilitará cuando se incorpore una fuente verificada."
            className="min-h-64"
          />
        </Panel>
      </section>

      <Panel title="Resumen semanal" subtitle="Sin estación meteorológica asociada">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[560px] text-left text-sm">
            <thead className="border-b border-border bg-app text-xs uppercase tracking-wide text-secondary">
              <tr>
                <th scope="col" className="px-3 py-3 font-semibold">Día</th>
                <th scope="col" className="px-3 py-3 font-semibold">Temperatura</th>
                <th scope="col" className="px-3 py-3 font-semibold">Precipitación</th>
                <th scope="col" className="px-3 py-3 font-semibold">Humedad relativa</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {climateDemo.readings.map(({ day, temperature, precipitation, humidity }, index) => (
                <tr key={day} className={index % 2 === 0 ? 'bg-surface' : 'bg-app/60'}>
                  <th scope="row" className="px-3 py-3 font-medium text-content">{day}</th>
                  <td className="px-3 py-3 tabular-nums text-secondary">{temperature} °C</td>
                  <td className="px-3 py-3 tabular-nums text-secondary">{precipitation} mm</td>
                  <td className="px-3 py-3 tabular-nums text-secondary">{humidity} %</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  )
}
