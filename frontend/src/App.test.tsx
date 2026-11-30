import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import Dashboard from './pages/Dashboard'
import Climate from './pages/Climate'
import ModulePlaceholder from './pages/ModulePlaceholder'

describe('Dashboard', () => {
  it('identifica claramente la información demostrativa', () => {
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )

    expect(screen.getByRole('note')).toHaveTextContent(/indicadores y eventos de esta vista son simulados/i)
  })

})

describe('Climate', () => {
  it('identifica como simulados los indicadores y gráficos', () => {
    render(
      <MemoryRouter>
        <Climate />
      </MemoryRouter>,
    )

    expect(screen.getByText(/no son observaciones ni pronósticos reales/i)).toBeInTheDocument()
    expect(screen.getByRole('table')).toBeInTheDocument()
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
