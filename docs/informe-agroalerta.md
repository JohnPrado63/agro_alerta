# Informe del sistema AgroAlerta

**Fecha:** 30 de noviembre de 2026  
**Ámbito geográfico previsto:** región Ayacucho, Perú  
**Estado del documento:** descripción del propósito, alcance previsto y estado actual del proyecto

> **Nota importante:** AgroAlerta se encuentra en una etapa inicial de desarrollo. Las cifras y gráficas visibles en la interfaz son demostrativas; no son mediciones reales, predicciones operativas ni alertas oficiales. Las funciones descritas como futuras requieren integración de fuentes, desarrollo y validación antes de utilizarse en decisiones agrícolas.

## 1. Resumen ejecutivo

AgroAlerta es una plataforma web modular concebida para reunir información climática y agrícola de Ayacucho y convertirla, progresivamente, en información útil para el monitoreo de riesgos y la planificación agrícola.

La visión del sistema comprende la consulta de indicadores y series climáticas, la visualización territorial de estaciones y zonas agrícolas, la gestión de datos, la preparación de alertas agroclimáticas, el análisis predictivo, la presentación de recomendaciones y la elaboración de reportes. Para lograrlo, la arquitectura contempla una interfaz web, una API, una base de datos geoespacial y componentes de procesamiento y análisis.

**En su estado actual, AgroAlerta es principalmente una base técnica y una demostración navegable.** Tiene un dashboard y una pantalla climática con información simulada, rutas para otros módulos y una API básica de estado. Todavía no integra datasets oficiales, no publica alertas reales, no ejecuta modelos predictivos y no genera recomendaciones agrícolas operativas.

## 2. ¿Qué problema busca resolver?

La propuesta busca atender dificultades comunes en el uso de información agroclimática:

- Datos de clima, cultivos y territorio distribuidos entre distintas fuentes o formatos.
- Dificultad para relacionar condiciones meteorológicas con zonas, campañas y cultivos concretos.
- Necesidad de reconocer oportunamente condiciones que podrían afectar las actividades agrícolas.
- Falta de una vista común para consultar indicadores, antecedentes, riesgos y fuentes de información.
- Dificultad para convertir los datos disponibles en orientación clara para productores y equipos técnicos.

AgroAlerta pretende facilitar ese acceso y contexto en una plataforma regional. Estos son los problemas que el proyecto **busca abordar**; la eficacia de la solución deberá comprobarse cuando se disponga de datos reales y usuarios de validación.

## 3. Objetivos del sistema

### Objetivo general

Desarrollar una plataforma de monitoreo y análisis agroclimático que apoye la comprensión de las condiciones de Ayacucho y, en etapas futuras, la preparación de alertas y recomendaciones agrícolas basadas en información verificable.

### Objetivos específicos

1. Organizar datos climáticos, agrícolas y territoriales con su fuente, fecha, unidad y cobertura.
2. Presentar indicadores y tendencias de manera comprensible.
3. Relacionar registros con estaciones, distritos, cultivos y campañas cuando esa información esté disponible.
4. Detectar situaciones de riesgo mediante criterios transparentes y validados.
5. Explorar modelos predictivos únicamente cuando existan datos suficientes y resultados evaluados.
6. Proporcionar orientación contextual como apoyo a la decisión, sin sustituir el criterio técnico o las comunicaciones oficiales.
7. Generar reportes reproducibles a partir de información trazable.

## 4. Usuarios previstos

Los siguientes perfiles son destinatarios potenciales de la solución y deben confirmarse con las personas interesadas:

- **Productores y asociaciones agrícolas:** consulta de condiciones y avisos pertinentes para sus zonas y cultivos.
- **Técnicos y profesionales agrarios:** seguimiento de variables, revisión de riesgos y preparación de orientación técnica.
- **Personal de instituciones públicas y gobiernos locales:** consulta territorial y elaboración de reportes para planificación.
- **Analistas y responsables de datos:** revisión de fuentes, cobertura, calidad y actualizaciones.
- **Administradores del sistema:** configuración de usuarios, fuentes, permisos y operación, cuando se implemente autenticación.

## 5. ¿Qué hará el sistema cuando alcance su alcance previsto?

### 5.1 Monitoreo climático

Consultar y presentar observaciones y, si se integra una fuente apropiada, pronósticos. La información deberá especificar variable, unidad, periodo, ubicación, fuente y fecha de actualización.

### 5.2 Visualización territorial

Mostrar estaciones, límites administrativos, áreas agrícolas y cultivos sobre un mapa cuando existan coordenadas y capas geográficas verificadas.

### 5.3 Alertas agroclimáticas

Organizar avisos por fenómeno, nivel de riesgo, fecha y ámbito geográfico. La plataforma podrá preparar alertas a partir de fuentes oficiales o reglas aprobadas, pero su publicación y carácter oficial dependerán de la fuente y del proceso institucional que se establezca.

### 5.4 Análisis predictivo

Evaluar la posibilidad de estimar condiciones o riesgos futuros a partir de datos históricos y actuales. Antes de mostrar resultados, será necesario entrenar y validar cada modelo, documentar sus datos y métricas, y comunicar sus limitaciones e incertidumbre.

### 5.5 Recomendaciones agrícolas

Presentar sugerencias contextualizadas según el riesgo, la zona, el cultivo y la etapa fenológica, cuando esos datos y criterios hayan sido validados por especialistas. Cada sugerencia debería mostrar su justificación, fuente, fecha y condiciones de aplicación.

### 5.6 Gestión de datasets y reportes

Facilitar el registro de fuentes, cobertura, frecuencia y calidad de los datasets y, posteriormente, generar informes a partir de los datos disponibles y sus referencias.

## 6. Módulos previstos y estado actual

| Módulo | Propósito previsto | Estado observado en el proyecto |
|---|---|---|
| Dashboard | Resumir indicadores, avisos y actividad del sistema. | Interfaz implementada con valores y eventos demostrativos. No representa datos operativos. |
| Monitoreo climático | Consultar variables y tendencias climáticas. | Gráficas, tarjetas y tabla con una serie simulada; no hay estaciones conectadas. |
| Mapa agrícola | Explorar capas, estaciones y zonas agrícolas. | Vista preparada; no hay capas geográficas cargadas. |
| Alertas agroclimáticas | Consultar avisos por nivel, fenómeno y zona. | Estructura visual preparada; no hay avisos cargados ni filtros conectados. |
| Modelo predictivo | Consultar pronósticos y evaluar su desempeño. | Vista preparada; no se muestran predicciones ni existe un modelo operativo. |
| Recomendaciones | Organizar acciones sugeridas por cultivo, etapa y prioridad. | Vista preparada; no hay motor de recomendaciones ni resultados disponibles. |
| Gestión agrícola | Consultar cultivos, estadísticas y calendario agrícola. | Vista preparada; aún no hay fichas o calendario configurados en la interfaz. |
| Datasets | Registrar fuentes, importaciones y calidad de datos. | Hay entidades iniciales en el modelo de base de datos; no existe un flujo de importación expuesto en la API. |
| Reportes | Preparar y exportar informes. | Vista previa sin datos; la exportación está deshabilitada. |

## 7. ¿Qué ejecuta el sistema?

### Lo que ejecuta actualmente

- Sirve una aplicación web con rutas para el dashboard y los módulos descritos.
- Presenta datos de demostración en el dashboard y en la página de clima.
- Expone un endpoint de salud de la API (`/api/v1/health`).
- Define modelos iniciales de base de datos para territorios, estaciones, registros climáticos, cultivos, estadísticas agrícolas, importaciones, calidad, alertas, versiones de modelos y recomendaciones.
- Proporciona configuración de desarrollo y despliegue mediante Docker Compose y una base PostgreSQL/PostGIS.

La existencia de una pantalla o de una entidad de base de datos **no significa que la función completa esté disponible**. Por ejemplo, hay estructuras para importaciones y reportes de calidad, pero todavía no un proceso de carga y validación utilizable desde la aplicación.

### Procesos que se podrían implementar después

Un flujo futuro de procesamiento podría:

1. Recibir datos de fuentes autorizadas y registrar su procedencia.
2. Conservar los archivos originales y preparar copias de trabajo.
3. Validar formato, unidades, fechas, duplicados, valores faltantes y consistencia.
4. Normalizar los registros y relacionarlos con estaciones, distritos, cultivos y campañas.
5. Almacenar los datos procesados y habilitar consultas, gráficas y capas territoriales.
6. Aplicar reglas o modelos validados para detectar y comunicar riesgos.
7. Generar recomendaciones informativas y reportes con trazabilidad.

Este flujo es una propuesta de evolución; no debe interpretarse como una capacidad ya desplegada.

## 8. ¿Qué recomendaría AgroAlerta?

Una vez implementado y validado, el sistema podría **sugerir medidas para apoyar la decisión humana**, por ejemplo, acciones preventivas relacionadas con un riesgo climático y un cultivo determinado. La recomendación específica dependerá de datos y criterios agronómicos que todavía deben definirse con especialistas.

Para ser responsable y útil, cada recomendación debería incluir:

- El riesgo o condición que la motiva.
- La zona, cultivo y etapa a la que aplica.
- La acción sugerida y su justificación.
- La fuente y el periodo de los datos utilizados.
- La vigencia y las limitaciones de la recomendación.
- El nivel de incertidumbre cuando se base en un pronóstico o modelo.
- Una indicación clara de si es orientación técnica o un aviso oficial.

**AgroAlerta no ejecuta labores agrícolas en el campo.** No siembra, riega, fumiga ni controla equipos. Su función prevista es procesar información y mostrar avisos o sugerencias para que las personas responsables evalúen y decidan qué hacer. Tampoco se debe atribuir carácter oficial a una alerta o recomendación sin una fuente y autorización institucional apropiadas.

## 9. Arquitectura técnica

La arquitectura definida separa presentación, API, persistencia, datos y análisis:

- **Frontend:** React, TypeScript y Vite; navegación con React Router, componentes de visualización con Recharts y estilos con Tailwind CSS.
- **Backend:** Python con FastAPI y Pydantic para la API; SQLAlchemy para el acceso y modelado de datos.
- **Base de datos:** PostgreSQL con PostGIS previsto para información relacional y geoespacial.
- **Datos y análisis:** directorios previstos para etapas de datos y preparación de componentes analíticos con Pandas, NumPy y Scikit-learn.
- **Despliegue:** Docker Compose para los servicios de frontend, API y base de datos.

En esta fase, la API implementada se limita al endpoint de salud. La arquitectura y los modelos de dominio constituyen una preparación para ampliar el sistema, no una API funcional para todos los módulos.

## 10. Datos, trazabilidad y calidad

La disponibilidad y confiabilidad de los datos condicionan el valor de las alertas y recomendaciones. Antes de usar una fuente se debe verificar:

- Autoridad, licencia, permisos de uso y condiciones de redistribución.
- Cobertura geográfica, frecuencia y retraso de publicación.
- Unidades, formato, zona horaria y convenciones de fechas.
- Continuidad, faltantes, duplicados y valores anómalos.
- Correspondencia entre estaciones, coordenadas y divisiones territoriales.
- Método para actualizar, corregir y conservar versiones.

El proyecto reserva etapas `raw`, `staging`, `processed` y `external` para organizar el flujo de datos, pero actualmente indica que no incluye datasets reales. La incorporación de fuentes debe diseñarse y verificarse antes de presentar valores como observaciones oficiales.

## 11. Beneficios esperados

Si se implementa y valida adecuadamente, AgroAlerta podría:

- Reducir el esfuerzo de consultar información dispersa.
- Facilitar la lectura de condiciones climáticas por ubicación y periodo.
- Ayudar a priorizar la atención de posibles riesgos agroclimáticos.
- Mejorar la trazabilidad de los datos y de los reportes.
- Apoyar la planificación de productores y equipos técnicos.
- Proporcionar una base común para análisis y comunicación institucional.

Estos beneficios son resultados esperados, no resultados medidos en la versión actual.

## 12. Limitaciones y riesgos

1. **Datos demostrativos:** una cifra de muestra puede confundirse con información real si no se mantiene una identificación visible.
2. **Ausencia de fuentes conectadas:** no es posible validar cobertura, actualidad ni exactitud de indicadores operativos.
3. **Riesgo de falsas alarmas o de omisiones:** cualquier regla de alerta requerirá umbrales, pruebas y revisión experta.
4. **Incertidumbre de los modelos:** un pronóstico no debe presentarse como certeza; su desempeño debe medirse por horizonte y contexto.
5. **Recomendaciones fuera de contexto:** una orientación agrícola depende también del cultivo, etapa, suelo, disponibilidad de agua y prácticas locales.
6. **Seguridad y control de acceso:** autenticación y autorización están pendientes; deben diseñarse antes de habilitar cargas o administración de datos.
7. **Responsabilidad institucional:** deben definirse responsables para aprobar, publicar y retirar avisos o recomendaciones.
8. **Calidad y mantenimiento:** la integración de fuentes requiere procedimientos para fallos, cambios de formato y correcciones.

## 13. Hoja de ruta recomendada

### Fase 1: definir alcance y usuarios

- Confirmar usuarios, zonas prioritarias, cultivos y decisiones que se espera apoyar.
- Acordar qué constituye una alerta y quién puede validarla o publicarla.
- Definir fuentes candidatas, permisos, responsables y periodicidad.

### Fase 2: establecer la base de datos operativa

- Diseñar contratos de API y tablas necesarias para observaciones, fuentes, estaciones y cobertura.
- Implementar cargas reproducibles, validaciones de calidad y registro de errores.
- Añadir pruebas que cubran datos incompletos, duplicados y valores fuera de rango.

### Fase 3: completar el módulo climático

- Conectar una fuente aprobada y mostrar unidades, ubicación, periodo y actualización.
- Derivar tarjetas desde la misma serie que alimenta las gráficas y tablas.
- Diferenciar claramente estados de carga, ausencia de datos y error de fuente.

### Fase 4: desarrollar mapa y alertas

- Incorporar capas geográficas verificadas y habilitar controles que correspondan a datos disponibles.
- Implementar filtros, historial, nivel, vigencia y zona para avisos.
- Validar las reglas de alerta con especialistas y responsables institucionales.

### Fase 5: agricultura, predicción y recomendaciones

- Completar registros de cultivos, campañas y estadísticas.
- Construir y evaluar modelos con datos apropiados; documentar métricas, sesgos y límites.
- Diseñar recomendaciones revisables y explicables, con aprobación técnica.

### Fase 6: reportes, seguridad y operación

- Generar reportes reproducibles con fuentes y metodología.
- Implementar autenticación, permisos, auditoría y políticas de respaldo.
- Probar rendimiento, accesibilidad, seguridad y recuperación ante fallos.

## 14. Indicadores para evaluar el proyecto

Las metas numéricas deben acordarse con las instituciones y usuarios. Se recomienda medir, como mínimo:

- Porcentaje de registros completos y válidos por fuente.
- Antigüedad y frecuencia de actualización de los datos.
- Cobertura de estaciones, distritos y cultivos prioritarios.
- Tiempo entre la publicación de una fuente y su disponibilidad en la plataforma.
- Tasa de alertas confirmadas, falsas alarmas y eventos no detectados.
- Desempeño de cada modelo por variable, zona y horizonte de predicción.
- Comprensión y utilidad de las recomendaciones para los usuarios.
- Disponibilidad de la plataforma, errores de API y tiempo de respuesta.

## 15. Conclusión

AgroAlerta es una propuesta de plataforma regional para integrar monitoreo climático, datos agrícolas y análisis agroclimático. El proyecto ya cuenta con una interfaz navegable, una base de arquitectura, modelos iniciales de datos y una API de salud. Su principal valor funcional —datos reales integrados, mapas operativos, alertas, predicciones y recomendaciones— todavía está pendiente.

El siguiente paso recomendado es acordar usuarios, fuentes y criterios de validación y, a partir de ello, completar el módulo climático con datos trazables. Luego podrán desarrollarse de forma responsable el mapa, las alertas y las funciones analíticas. Hasta entonces, la interfaz debe seguir identificando sus valores como demostrativos y no presentarlos como información para decisiones de campo.

## Referencias del proyecto

- [README del repositorio](../README.md)
- [Resumen de arquitectura](./architecture/overview.md)
- [Modelos iniciales de dominio](../backend/app/models/entities.py)
- [Endpoint de salud de la API](../backend/app/api/v1/endpoints/health.py)
- [Descripción de las etapas de datos](../data/README.md)
