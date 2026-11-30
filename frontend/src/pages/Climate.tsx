import { CloudRain, Droplets, Gauge, Thermometer } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { climateDemo } from '../data/climateDemo'

const icons = [Thermometer, CloudRain, Droplets, Gauge]

export default function Climate() {
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-leaf">Monitoreo climático</p>
          <h1 className="mt-1 text-2xl font-bold text-gray-900">Condiciones y tendencias</h1>
          <p className="mt-1 text-sm text-gray-500">Vista demostrativa para la región de Ayacucho</p>
        </div>
        <span className="rounded-full border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-800">
          {climateDemo.label}
        </span>
      </div>

      <div role="note" className="rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-3 text-sm text-amber-900">
        <strong>Importante:</strong> {climateDemo.source}
      </div>

      <section aria-label="Indicadores climáticos" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {climateDemo.indicators.map(({ label, value, detail }, index) => {
          const Icon = icons[index]
          return (
            <article key={label} className="rounded-xl border border-gray-200/80 bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-sm font-medium text-gray-500">{label}</p>
                  <p className="mt-2 text-2xl font-bold text-gray-900">{value}</p>
                </div>
                <div className="rounded-lg bg-mint p-2.5 text-leaf">
                  <Icon aria-hidden="true" className="h-5 w-5" />
                </div>
              </div>
              <p className="mt-3 text-xs text-gray-400">{detail}</p>
            </article>
          )
        })}
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <article className="rounded-xl border border-gray-200/80 bg-white p-5 shadow-sm">
          <div>
            <h2 className="font-semibold text-gray-900">Temperatura</h2>
            <p className="mt-1 text-xs text-gray-400">Serie ilustrativa semanal · °C</p>
          </div>
          <div className="mt-5 h-72" role="img" aria-label="Gráfico demostrativo de temperatura durante siete días">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={climateDemo.readings} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#edf0eb" vertical={false} />
                <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#8a948d' }} />
                <YAxis unit="°" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#8a948d' }} />
                <Tooltip formatter={(value) => [`${value} °C`, 'Temperatura DEMO']} />
                <Line type="monotone" dataKey="temperature" stroke="#2F7D4C" strokeWidth={3} dot={{ r: 4, fill: '#2F7D4C' }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="rounded-xl border border-gray-200/80 bg-white p-5 shadow-sm">
          <div>
            <h2 className="font-semibold text-gray-900">Precipitación</h2>
            <p className="mt-1 text-xs text-gray-400">Valores ilustrativos por día · mm</p>
          </div>
          <div className="mt-5 h-72" role="img" aria-label="Gráfico demostrativo de precipitación durante siete días">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={climateDemo.readings} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#edf0eb" vertical={false} />
                <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#8a948d' }} />
                <YAxis unit=" mm" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#8a948d' }} />
                <Tooltip formatter={(value) => [`${value} mm`, 'Precipitación DEMO']} />
                <Bar dataKey="precipitation" fill="#4297B5" radius={[5, 5, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <section className="rounded-xl border border-gray-200/80 bg-white p-5 shadow-sm">
        <h2 className="font-semibold text-gray-900">Resumen semanal</h2>
        <p className="mt-1 text-xs text-gray-400">Datos de demostración, sin estación meteorológica asociada</p>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full min-w-[520px] text-left text-sm">
            <thead className="border-b border-gray-100 text-xs uppercase tracking-wide text-gray-400">
              <tr>
                <th scope="col" className="pb-3 font-medium">Día</th>
                <th scope="col" className="pb-3 font-medium">Temperatura</th>
                <th scope="col" className="pb-3 font-medium">Precipitación</th>
                <th scope="col" className="pb-3 font-medium">Humedad relativa</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {climateDemo.readings.map(({ day, temperature, precipitation, humidity }) => (
                <tr key={day} className="text-gray-700">
                  <th scope="row" className="py-3 font-medium text-gray-900">{day}</th>
                  <td className="py-3">{temperature} °C</td>
                  <td className="py-3">{precipitation} mm</td>
                  <td className="py-3">{humidity} %</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
