# AgroAlerta

Plataforma web modular en desarrollo para monitoreo climático y análisis agrícola en la región Ayacucho, Perú. El proyecto busca organizar información climática, agrícola y territorial para apoyar el seguimiento de riesgos y, en etapas futuras, la toma de decisiones de productores y equipos técnicos.

> **Estado del proyecto:** primera etapa técnica y demostrativa. Las cifras y gráficas actuales son simuladas; no son observaciones, pronósticos ni alertas oficiales.

## ¿Qué busca resolver?

AgroAlerta busca facilitar la consulta conjunta de información que puede estar distribuida en varias fuentes, relacionando variables climáticas con ubicaciones y actividades agrícolas. La visión del sistema incluye monitoreo, visualización territorial, alertas, análisis y orientación agrícola basada en datos verificables.

## Estado funcional

| Módulo | Estado actual |
|---|---|
| Dashboard | Panel navegable con indicadores, gráfica y eventos de demostración. |
| Monitoreo climático | Gráficas y resumen semanal alimentados por datos de ejemplo; sin estaciones conectadas. |
| Mapa agrícola | Vista preparada; aún no hay capas geográficas cargadas. |
| Alertas agroclimáticas | Vista preparada; no se reciben ni publican alertas reales. |
| Modelo predictivo | Interfaz preparada; no hay modelos entrenados ni predicciones operativas. |
| Recomendaciones | Interfaz preparada; no existe aún un motor de recomendaciones. |
| Gestión agrícola | Vista preparada; faltan datos regionales de cultivos y calendario. |
| Datasets | Hay modelos iniciales para registrar importaciones y calidad; no hay flujo de carga disponible en la interfaz o API. |
| Reportes | Vista previa sin datos; la exportación todavía no está habilitada. |
| API | Implementa únicamente el endpoint de salud `/api/v1/health`. |

La presencia de una vista o un modelo de base de datos no implica que el módulo esté operativo. La plataforma no ejecuta labores agrícolas, no controla equipos del campo y no sustituye el criterio técnico o la comunicación oficial de las instituciones.

## Alcance previsto

Cuando se integren fuentes autorizadas y se validen las reglas de negocio, AgroAlerta podrá evolucionar para:

- Consultar observaciones y tendencias climáticas con fuente, unidad, ubicación y fecha de actualización.
- Mostrar estaciones, límites territoriales, áreas agrícolas y cultivos en un mapa.
- Organizar alertas por fenómeno, nivel de riesgo, fecha y zona.
- Evaluar modelos predictivos y comunicar su desempeño e incertidumbre.
- Presentar recomendaciones contextualizadas por cultivo, zona y etapa agrícola, revisadas por especialistas.
- Registrar fuentes, cobertura y calidad de los datasets y generar reportes trazables.

Estas son capacidades planificadas, no funciones disponibles en la versión actual. Toda recomendación futura debe servir como apoyo a la decisión humana y mostrar su justificación, fuente, periodo y limitaciones.

## Arquitectura

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, React Router, Recharts y Axios.
- **Backend:** Python, FastAPI, Pydantic y SQLAlchemy; migraciones con Alembic.
- **Base de datos:** PostgreSQL con PostGIS previsto para datos geoespaciales.
- **Análisis:** Pandas, NumPy y Scikit-learn preparados para etapas futuras.
- **Infraestructura:** Docker Compose.
- **Pruebas:** Pytest para backend y Vitest para frontend.

```text
AGROALERTA/
├── frontend/src/          # Interfaz, rutas, layouts, páginas y datos demo
├── backend/app/           # API, configuración, base de datos y modelos
├── backend/migrations/    # Migraciones Alembic
├── backend/tests/         # Pruebas del backend
├── data/                  # Etapas previstas: raw, staging, processed, external
├── intelligence/          # Espacio para análisis y modelos futuros
├── database/              # Recursos de base de datos
├── docs/                  # Arquitectura e informes del proyecto
└── infrastructure/docker/ # Recursos de infraestructura
```

Los modelos iniciales incluyen entidades para divisiones territoriales, estaciones, registros climáticos, cultivos, estadísticas agrícolas, importaciones, calidad de datos, alertas, versiones de modelos y recomendaciones. Aún no hay datasets reales incorporados. Para más detalle, consulta el [informe del sistema](docs/informe-agroalerta.md) y el [resumen de arquitectura](docs/architecture/overview.md).

## Requisitos

- Node.js 22 o superior
- Python 3.13 o superior
- Docker Desktop (opcional, para ejecutar todos los servicios con Compose)

## Configuración y ejecución local

Abre dos terminales de PowerShell desde la raíz del repositorio.

### 1. Frontend

```powershell
Set-Location .\frontend
npm install
npm run dev
```

Abre la URL que indique Vite, normalmente `http://localhost:5173`. No abras `index.html` directamente como archivo local: Vite debe servir la aplicación y procesar sus estilos.

`npm install` es necesario la primera vez o cuando cambien las dependencias.

### 2. Backend

En otra terminal, instala y ejecuta la API:

```powershell
Set-Location .\backend
Copy-Item ..\.env.example .\.env # solo la primera vez
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

La API estará disponible en `http://localhost:8000` y su documentación OpenAPI/Swagger en `http://localhost:8000/docs`. El frontend muestra el estado de conexión de la API. La configuración local se define mediante variables de entorno; consulta `.env.example`.

> La API de esta etapa expone el endpoint de salud, no endpoints funcionales para los módulos climáticos o agrícolas.

## Ejecución con Docker Compose

Desde la raíz del repositorio:

```powershell
docker compose up --build
```

Servicios:

- Frontend: `http://localhost:5173`
- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- PostgreSQL/PostGIS: `localhost:5432`

En Compose, Nginx sirve el frontend, reenvía `/api/` al backend y entrega `index.html` para que React Router resuelva las rutas de la aplicación.

## Migraciones de base de datos

Desde `backend` y con el entorno virtual activado:

```powershell
alembic upgrade head
alembic revision --autogenerate -m "descripcion"
```

## Pruebas y compilación

Backend:

```powershell
Set-Location .\backend
pytest
```

Frontend:

```powershell
Set-Location .\frontend
npm test
npm run build
```

## Datos, seguridad y limitaciones

- Los datos que se muestran en la interfaz son demostrativos y no deben utilizarse para decisiones agrícolas.
- No están integradas fuentes oficiales ni capas geográficas reales.
- Los modelos predictivos, alertas operativas y recomendaciones están pendientes de desarrollo y validación.
- La autenticación y autorización de usuarios están pendientes.
- Antes de incorporar una fuente se deben verificar su procedencia, permisos, cobertura, frecuencia, unidades y calidad.
- Una futura alerta solo deberá presentarse como oficial si su fuente y el proceso institucional correspondiente lo respaldan.

## Próximos pasos recomendados

1. Acordar usuarios, zonas prioritarias, cultivos y fuentes de información.
2. Implementar la carga y validación de datos con trazabilidad.
3. Conectar el módulo climático y verificar que tarjetas, gráficas y tablas compartan la misma fuente.
4. Incorporar capas geográficas y luego desarrollar alertas con criterios validados.
5. Completar gestión agrícola y datasets antes de entrenar modelos.
6. Evaluar predicciones y recomendaciones con especialistas y usuarios.
7. Añadir reportes, autenticación, permisos y controles operativos.
