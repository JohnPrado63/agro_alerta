import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'
import Dashboard from './pages/Dashboard'
import Climate from './pages/Climate'
import ModulePlaceholder from './pages/ModulePlaceholder'
import { intelligenceApi } from './services/intelligenceApi'

afterEach(() => {
  vi.restoreAllMocks()
})

const dashboardResponse = {
  fecha_actualizacion: '2026-11-29',
  kpis: {
    estaciones_monitoreadas: 5,
    distritos_cubiertos: 115,
    registros_observados_omm: 17925,
    completitud_global_pct: 89.95,
    alertas_activas_count: 0,
    precision_modelo_24h_auc: 0.956,
  },
  serie_regional_14d: [],
  ultimas_alertas: [
    {
      estacion_id: '000664',
      estacion_nombre: 'Wayllapampa',
      provincia: 'HUAMANGA',
      distrito: 'PACAYCASA',
      altitud_msnm: 2470,
      fecha_emision: '2026-11-29',
      fenomeno: 'HELADA',
      probabilidad_24h_pct: 5,
      tmin_pronosticada_24h_c: 8.7,
      nivel_riesgo: 'BAJO' as const,
    },
  ],
}

describe('Dashboard', () => {
  it('muestra KPIs respaldados por la respuesta del backend', async () => {
    vi.spyOn(intelligenceApi, 'getDashboard').mockResolvedValueOnce(dashboardResponse)

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )

    expect(await screen.findByText('Completitud OMM')).toBeInTheDocument()
    expect(screen.getByText('Cobertura en 115 distritos agrícolas')).toBeInTheDocument()
    expect(screen.getByText('89.95')).toBeInTheDocument()
    expect(screen.getByText('17,925 registros diarios válidos')).toBeInTheDocument()
    expect(screen.getByText('ROC-AUC modelo +24h')).toBeInTheDocument()
    expect(screen.getByText('95.6')).toBeInTheDocument()
    expect(screen.getByText('Métricas de validación del modelo')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Comportamiento térmico regional (últimos 14 días)' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Vigilancia de heladas (+24h)' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Cobertura de estaciones meteorológicas' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Estado de modelos y canalizaciones' })).toBeInTheDocument()
    expect(screen.getAllByText('Wayllapampa')).toHaveLength(2)
    expect(screen.getByText('Tmin estimada: 8.7 °C')).toBeInTheDocument()
    expect(screen.getByText('2,470 m')).toBeInTheDocument()
    expect(screen.getByText('s. n. m.')).toBeInTheDocument()
    expect(screen.getAllByText('PACAYCASA · HUAMANGA')).toHaveLength(2)
    const stationCard = screen.getByText('000664').closest('.station-card')
    expect(stationCard?.textContent).toContain('Código SENAMHI')
    expect(stationCard?.textContent).toContain('BAJO')
    expect(stationCard?.textContent).toContain('8.7 °C')
    expect(stationCard?.textContent).not.toContain('5%')
    expect(screen.queryByRole('img', {
      name: 'Gráfico comparativo de probabilidad de helada a 24 horas por estación',
    })).not.toBeInTheDocument()
    expect(screen.queryByText('Observaciones válidas')).not.toBeInTheDocument()
  })

  it('muestra un error recuperable si la API no responde', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {})
    vi.spyOn(intelligenceApi, 'getDashboard')
      .mockRejectedValueOnce(new Error('API unavailable'))
      .mockResolvedValueOnce(dashboardResponse)

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )

    fireEvent.click(await screen.findByRole('button', { name: 'Reintentar' }))

    expect(await screen.findByText('Completitud OMM')).toBeInTheDocument()
  })
})

describe('Climate', () => {
  it('muestra observaciones recibidas de la API', async () => {
    vi.spyOn(intelligenceApi, 'getMonitoreo').mockResolvedValueOnce({
      estacion: {
        estacion_id: '000665',
        nombre: 'Los Morochucos',
        provincia: 'CANGALLO',
        distrito: 'LOS MOROCHUCOS',
        altitud: 3330,
        lat: -13.551,
        lon: -74.195,
      },
      resumen_periodo: {
        tmin_minima_c: 4.2,
        tmax_maxima_c: 21.3,
        pp_acumulada_mm: 12.5,
        dias_helada_0c: 0,
        dias_helada_agro_2c: 0,
      },
      serie_diaria: [
        { fecha: '2026-11-29', tmin_c: 4.2, tmax_c: 21.3, pp_mm: 0, hr_pct: 55 },
      ],
      indices_mensuales: [],
    })

    render(
      <MemoryRouter>
        <Climate />
      </MemoryRouter>,
    )

    expect(await screen.findByText('Tmin Mínima del Periodo')).toBeInTheDocument()
    expect(screen.getByText('4.2 °C')).toBeInTheDocument()
  })
})

describe('Módulos', () => {
  it('renderiza una vista para cada módulo configurado', () => {
    const titles = [
      'Mapa agrícola',
      'Alertas agroclimáticas',
      'Modelo predictivo',
      'Modelo prescriptivo',
      'Gestión de datasets',
      'Gestión agrícola',
      'Reportes',
    ]

    for (const title of titles) {
      render(
        <MemoryRouter>
          <ModulePlaceholder title={title} />
        </MemoryRouter>,
      )

      expect(screen.getByRole('heading', { level: 1, name: title })).toBeInTheDocument()
    }
  })
})
