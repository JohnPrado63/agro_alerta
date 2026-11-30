import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import Dashboard from './pages/Dashboard'
import Climate from './pages/Climate'

describe('Dashboard', () => {
  it('identifica claramente la información demostrativa', () => {
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )

    expect(screen.getByText('DATOS DEMO / SIMULADOS')).toBeInTheDocument()
  })

  describe('Climate', () => {
    it('identifica como simulados los indicadores y gráficos', () => {
      render(
        <MemoryRouter>
          <Climate />
        </MemoryRouter>,
      )

      expect(screen.getByText('DEMO / DATOS SIMULADOS')).toBeInTheDocument()
      expect(screen.getByText(/no son observaciones ni pronósticos reales/i)).toBeInTheDocument()
      expect(screen.getByRole('table')).toBeInTheDocument()
    })
  })
})
