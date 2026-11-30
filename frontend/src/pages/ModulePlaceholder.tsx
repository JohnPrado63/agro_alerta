import {
  AlertTriangle, BarChart3, CalendarDays, Check, ClipboardList, Database,
  Download, FileText, Layers, Map, MapPinned, Sprout, Wheat,
} from 'lucide-react'
import { EmptyState, PageHeader, Panel } from '../components/ui'

const moduleInfo = {
  'Mapa agrícola': {
    section: 'Monitoreo',
    description: 'Explora capas de referencia, áreas agrícolas y estaciones de monitoreo en Ayacucho.',
    icon: Map,
  },
  'Alertas agroclimáticas': {
    section: 'Monitoreo',
    description: 'Consulta avisos agroclimáticos por nivel de riesgo, fenómeno y zona.',
    icon: AlertTriangle,
  },
  'Modelo predictivo': {
    section: 'Análisis',
    description: 'Compara observaciones y pronósticos cuando se conecte un modelo validado.',
    icon: BarChart3,
  },
  'Modelo prescriptivo': {
    section: 'Análisis',
    description: 'Organiza recomendaciones agrícolas por cultivo y etapa fenológica.',
    icon: Sprout,
  },
  'Gestión de datasets': {
    section: 'Gestión',
    description: 'Administra la información de origen y cobertura de los conjuntos de datos.',
    icon: Database,
  },
  'Gestión agrícola': {
    section: 'Gestión',
    description: 'Consulta cultivos y calendario agrícola regional cuando se carguen fuentes verificadas.',
    icon: Wheat,
  },
  Reportes: {
    section: 'Gestión',
    description: 'Prepara informes institucionales a partir de información disponible en la plataforma.',
    icon: FileText,
  },
} as const

function MapWorkspace() {
  return (
    <div className="grid gap-5 xl:grid-cols-12">
      <Panel title="Mapa de referencia" subtitle="Capas geográficas de la región" className="xl:col-span-9">
        <EmptyState
          icon={MapPinned}
          title="No hay capas geográficas cargadas"
          description="El mapa se habilitará cuando se incorporen límites territoriales, estaciones y zonas de cultivo verificados."
          className="min-h-[28rem]"
        />
      </Panel>
      <Panel title="Capas y leyenda" subtitle="Disponibles al conectar cartografía" className="xl:col-span-3">
        <div className="space-y-3">
          {['Límites administrativos', 'Estaciones climáticas', 'Áreas agrícolas', 'Cultivos'].map((layer) => (
            <label key={layer} className="flex items-center gap-3 rounded-control border border-border px-3 py-3 text-sm text-secondary shadow-panel">
              <input type="checkbox" disabled className="h-4 w-4 rounded border-border accent-primary" />
              <Layers aria-hidden="true" className="h-4 w-4 text-muted" />
              {layer}
            </label>
          ))}
        </div>
        <p className="mt-4 text-xs leading-5 text-muted">Las capas están desactivadas porque todavía no hay fuentes cartográficas conectadas.</p>
      </Panel>
    </div>
  )
}

function AlertsWorkspace() {
  return (
    <div className="space-y-5">
      <Panel title="Filtros de avisos" subtitle="Los filtros estarán disponibles al integrar fuentes de alertas">
        <div className="flex flex-wrap gap-2">
          {['Helada', 'Lluvia intensa', 'Sequía', 'Granizo'].map((filter) => (
            <button key={filter} type="button" disabled className="rounded-badge border border-border bg-app px-3 py-1.5 text-sm text-muted disabled:cursor-not-allowed">
              {filter}
            </button>
          ))}
        </div>
      </Panel>
      <div className="grid gap-5 xl:grid-cols-12">
        <Panel title="Avisos por nivel" subtitle="Niveles institucionales de referencia" className="xl:col-span-4">
          <div className="space-y-3">
            {[
              ['Normal', 'bg-success'],
              ['Vigilancia', 'bg-watch'],
              ['Alerta', 'bg-alert'],
              ['Peligro', 'bg-danger'],
            ].map(([label, color]) => (
              <div key={label} className="flex items-center justify-between rounded-control border border-border px-3 py-2.5 shadow-panel">
                <span className="flex items-center gap-2 text-sm text-secondary">
                  <span className={`h-2.5 w-2.5 rounded-badge ${color}`} />
                  {label}
                </span>
                <span className="text-xs text-muted">Sin datos</span>
              </div>
            ))}
          </div>
        </Panel>
        <Panel title="Línea de tiempo" subtitle="Avisos ordenados por fecha" className="xl:col-span-8">
          <EmptyState
            icon={AlertTriangle}
            title="No hay avisos cargados"
            description="Cuando se conecte una fuente oficial, aquí aparecerán los avisos con su fecha, nivel y ámbito geográfico."
          />
        </Panel>
      </div>
    </div>
  )
}

function PredictiveWorkspace() {
  return (
    <div className="space-y-5">
      <div className="grid gap-5 xl:grid-cols-2">
        <Panel title="Observaciones" subtitle="Datos medidos">
          <EmptyState icon={BarChart3} title="Sin observaciones conectadas" description="Se mostrarán aquí una vez incorporadas series verificadas." />
        </Panel>
        <Panel title="Pronóstico" subtitle="Resultados del modelo">
          <EmptyState icon={BarChart3} title="Modelo no disponible" description="No hay predicciones cargadas. No se muestran valores ni niveles de confianza inventados." />
        </Panel>
      </div>
      <Panel title="Validación del modelo" subtitle="Las métricas se mostrarán solo después de entrenar y validar un modelo">
        <div className="grid gap-3 sm:grid-cols-3">
          {['Precisión', 'Confianza', 'Horizonte de pronóstico'].map((metric) => (
            <div key={metric} className="rounded-control border border-border bg-app p-4 shadow-panel">
              <p className="text-sm text-secondary">{metric}</p>
              <p className="mt-2 text-xl font-semibold tabular-nums text-content">—</p>
              <p className="mt-1 text-xs text-muted">Sin modelo validado</p>
            </div>
          ))}
        </div>
      </Panel>
    </div>
  )
}

function RecommendationsWorkspace() {
  return (
    <div className="grid gap-5 xl:grid-cols-12">
      <Panel title="Recomendaciones por cultivo" subtitle="Prioridad, acción sugerida y fecha" className="xl:col-span-8">
        <EmptyState
          icon={Sprout}
          title="No hay recomendaciones disponibles"
          description="Las recomendaciones aparecerán cuando existan datos de cultivo y criterios técnicos validados."
        />
      </Panel>
      <Panel title="Criterios de consulta" subtitle="Organización prevista">
        <div className="space-y-3">
          {['Cultivo', 'Etapa fenológica', 'Prioridad', 'Zona'].map((criterion) => (
            <div key={criterion} className="flex items-center justify-between border-b border-border py-2.5 text-sm">
              <span className="text-secondary">{criterion}</span>
              <span className="text-muted">Sin datos</span>
            </div>
          ))}
        </div>
      </Panel>
    </div>
  )
}

function DatasetsWorkspace() {
  return (
    <Panel title="Catálogo de datasets" subtitle="Fuentes, cobertura, frecuencia y estado de calidad">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="border-b border-border bg-app text-xs uppercase tracking-wide text-secondary">
            <tr>
              {['Dataset', 'Fuente', 'Cobertura', 'Frecuencia', 'Actualización', 'Calidad'].map((heading) => (
                <th scope="col" key={heading} className="px-3 py-3 font-semibold">{heading}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr>
              <td colSpan={6} className="px-3 py-12">
                <EmptyState icon={Database} title="Catálogo vacío" description="No hay datasets registrados. Los datos de demostración no se consideran fuentes de producción." className="min-h-40" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </Panel>
  )
}

function AgricultureWorkspace() {
  return (
    <div className="grid gap-5 xl:grid-cols-12">
      <Panel title="Cultivos de la región" subtitle="Fichas por cultivo y estado" className="xl:col-span-7">
        <EmptyState
          icon={Wheat}
          title="No hay fichas agrícolas cargadas"
          description="El catálogo podrá incluir cultivos como papa, maíz, quinua y haba cuando se definan fuentes y datos regionales."
        />
      </Panel>
      <Panel title="Calendario agrícola" subtitle="Etapas y actividades por campaña" className="xl:col-span-5">
        <EmptyState
          icon={CalendarDays}
          title="Calendario sin configurar"
          description="No se muestran fechas de siembra o cosecha sin información validada por zona y campaña."
        />
      </Panel>
    </div>
  )
}

function ReportsWorkspace() {
  return (
    <div className="grid gap-5 xl:grid-cols-12">
      <Panel
        title="Vista previa del reporte"
        subtitle="Formato institucional · preparado para impresión"
        className="xl:col-span-8"
        action={
          <button type="button" disabled className="inline-flex items-center gap-2 rounded-control bg-primary px-3 py-2 text-sm font-semibold text-white opacity-50 disabled:cursor-not-allowed">
            <Download className="h-4 w-4" />
            Exportar
          </button>
        }
      >
        <div className="mx-auto max-w-2xl border border-border bg-surface p-6 shadow-panel sm:p-10">
          <div className="flex items-start gap-3 border-b border-border pb-5">
            <span className="rounded-control bg-primary-soft p-2 text-primary"><FileText className="h-5 w-5" /></span>
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.12em] text-primary">AgroAlerta · Ayacucho</p>
              <h3 className="mt-1 text-lg font-bold text-content">Reporte agroclimático</h3>
              <p className="mt-1 text-sm text-muted">Vista previa sin datos cargados</p>
            </div>
          </div>
          <div className="py-8">
            <EmptyState icon={ClipboardList} title="Reporte sin contenido" description="Conecta fuentes de datos para generar un informe con periodo, zona, indicadores y referencias." className="min-h-48 border-0 bg-app/70" />
          </div>
          <div className="border-t border-border pt-4 text-xs text-muted">No se han generado resultados ni exportaciones.</div>
        </div>
      </Panel>
      <Panel title="Contenido del informe" subtitle="Secciones previstas" className="xl:col-span-4">
        <ol className="space-y-3">
          {['Resumen ejecutivo', 'Indicadores climáticos', 'Alertas y recomendaciones', 'Fuentes y metodología'].map((section) => (
            <li key={section} className="flex items-center gap-3 rounded-control border border-border px-3 py-3 text-sm text-secondary shadow-panel">
              <Check aria-hidden="true" className="h-4 w-4 text-muted" />
              {section}
            </li>
          ))}
        </ol>
        <p className="mt-4 text-xs leading-5 text-muted">La exportación se habilitará cuando el reporte tenga datos disponibles.</p>
      </Panel>
    </div>
  )
}

export default function ModulePlaceholder({ title }: { title: string }) {
  const module = moduleInfo[title as keyof typeof moduleInfo]
  if (!module) {
    return (
      <div className="space-y-6">
        <PageHeader eyebrow="Módulo" title={title} description="Esta sección todavía no tiene una vista configurada." />
        <EmptyState icon={ClipboardList} title="Vista no configurada" description="No se encontró una configuración para este módulo." />
      </div>
    )
  }

  const Icon = module.icon
  const content = {
    'Mapa agrícola': <MapWorkspace />,
    'Alertas agroclimáticas': <AlertsWorkspace />,
    'Modelo predictivo': <PredictiveWorkspace />,
    'Modelo prescriptivo': <RecommendationsWorkspace />,
    'Gestión de datasets': <DatasetsWorkspace />,
    'Gestión agrícola': <AgricultureWorkspace />,
    Reportes: <ReportsWorkspace />,
  }[title]

  return (
    <div className="space-y-6">
      <PageHeader eyebrow={module.section} title={title} description={module.description} updatedAt="Pendiente de fuente" />
      <div role="status" className="flex items-center gap-2 rounded-control border border-border bg-surface px-4 py-3 text-sm text-secondary shadow-panel">
        <Icon aria-hidden="true" className="h-4 w-4 shrink-0 text-primary" strokeWidth={1.8} />
        <span>Este módulo está preparado para integrar datos verificados. No se muestran resultados simulados.</span>
      </div>
      {content}
    </div>
  )
}
