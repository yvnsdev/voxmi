@"
# CASO DE USO END-TO-END - VoxMi
## Flujo completo desde onboarding hasta alerta

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Estado:** ✅ Validado para MVP

---

## 1. Actores del Sistema

| Actor | Rol | Responsabilidad |
|-------|-----|-----------------|
| **Administrador Empresa** | Admin RRHH | Configura organización, gestiona centros, revisa alertas |
| **Trabajador** | Empleado | Responde micropulsos |
| **OAL (Organismo Administrador)** | Ente externo | Supervisa múltiples empresas, revisa reportes |
| **Super Admin VoxMi** | Soporte técnico | Gestiona parámetros globales, monitoreo del sistema |

---

## 2. Flujo Completo (Resumen)
┌─────────────────────────────────────────────────────────────────────────────┐
│ FASES DEL FLUJO │
├─────────────────────────────────────────────────────────────────────────────┤
│ │
│ FASE 1: ONBOARDING │
│ ├── 1.1 Registro de organización │
│ ├── 1.2 Configuración de centros de costo │
│ ├── 1.3 Carga de trabajadores │
│ └── 1.4 Configuración de usuarios │
│ │
│ FASE 2: CALIBRACIÓN INICIAL │
│ ├── 2.1 Selección de parámetros por sector │
│ └── 2.2 Ejecución de simulación base (24 meses) │
│ │
│ FASE 3: OPERACIÓN CONTINUA │
│ ├── 3.1 Ciclo quincenal de micropulsos │
│ │ ├── 3.1.1 Apertura del ciclo (10 preguntas) │
│ │ ├── 3.1.2 Trabajadores responden │
│ │ ├── 3.1.3 Cierre y cálculo de IEP │
│ │ └── 3.1.4 Actualización de simulación │
│ └── 3.2 Monitoreo y alertas │
│ ├── 3.2.1 Visualización de dashboard │
│ ├── 3.2.2 Detección de concentración (DYNOR) │
│ └── 3.2.3 Generación de alertas │
│ │
│ FASE 4: REPORTES Y CIERRE │
│ ├── 4.1 Reporte normativo (OAL) │
│ └── 4.2 Exportación de datos │
│ │
└─────────────────────────────────────────────────────────────────────────────┘

text

---

## 3. FASE 1: ONBOARDING

### 3.1 Registro de organización

| Paso | Actor | Acción | Sistema |
|------|-------|--------|---------|
| 1 | Admin Empresa | Accede a `https://app.voxmi.cl/registro` | Muestra formulario |
| 2 | Admin Empresa | Completa datos: nombre empresa, rubro, RUT | Valida formato |
| 3 | Admin Empresa | Envía formulario | Crea organización en BD |
| 4 | Sistema | Genera usuario admin para la empresa | Retorna credenciales temporales |

**API:**
```http
POST /api/v1/auth/registro
{
  "empresa_nombre": "Acme Corp",
  "rubro": "servicios",
  "email_admin": "rrhh@acme.cl",
  "password": "********"
}
3.2 Configuración de centros de costo
Paso	Actor	Acción	Sistema
1	Admin Empresa	Login en dashboard	Muestra panel de configuración
2	Admin Empresa	Carga centros de costo (CSV o manual)	Valida y guarda
3	Sistema	Asigna IDs UUID a cada centro	Confirma carga
Ejemplo de centros:

Centro	Dotación
Operaciones	120
Ventas	45
Administración	30
3.3 Carga de trabajadores
Paso	Actor	Acción	Sistema
1	Admin Empresa	Sube archivo CSV con emails	Valida emails y centros
2	Sistema	Genera hash_id anónimo por trabajador	Guarda en BD
3	Sistema	Envía correo de bienvenida	Trabajador recibe instrucciones
API:

http
POST /api/v1/trabajadores/cargar
Content-Type: multipart/form-data

file: trabajadores.csv
3.4 Configuración de usuarios
Rol	Cantidad	Permisos
admin_empresa	1-3	Configuración, ver dashboard, exportar
comite	3-5	Ver dashboard, ver alertas
4. FASE 2: CALIBRACIÓN INICIAL
4.1 Selección de parámetros por sector
Paso	Actor	Acción	Sistema
1	Admin Empresa	Selecciona sector económico	Carga parámetros base (p_base, α₀)
2	Sistema	Aplica parámetros del sector (Educación, Salud, Industria, Servicios, Comercio)	Confirma configuración
Parámetros por sector:

Sector	p_base	α₀	γc	γa
Servicios	0.0126	0.35	0.12	0.20
Salud	0.0180	0.40	0.12	0.20
Industria	0.0150	0.38	0.12	0.20
4.2 Ejecución de simulación base (24 meses)
Paso	Actor	Acción	Sistema
1	Admin Empresa	Inicia simulación base	Ejecuta ABM con dotación actual
2	Sistema	Procesa 24 meses (tick por tick)	Calcula IEP, IGR, IRC, IRA
3	Sistema	Guarda resultados en evolucion_mensual	Dashboard ahora tiene datos históricos
API:

http
POST /api/v1/simulacion/ejecutar
{
  "organizacion_id": "uuid",
  "meses": 24
}
5. FASE 3: OPERACIÓN CONTINUA
5.1 Ciclo quincenal de micropulsos
5.1.1 Apertura del ciclo
Paso	Actor	Acción	Sistema
1	Sistema	Automático (cada 14 días)	Abre nuevo ciclo de micropulso
2	Sistema	Selecciona 10 preguntas según rotación	Genera cuestionario
3	Sistema	Crea tokens anónimos por trabajador	Envía correos con links únicos
Detalle de las 10 preguntas (MVP):

Tipo	Dimensiones	Preguntas
Agudas (siempre)	VA, EM, CR, VU	4
Crónicas (rotan)	CT, QL, DP, RC	4
Mixtas (rotan)	TV, CM, IT, CJ	2
Total	12	10
API:

http
POST /api/v1/micropulso/abrir
{
  "empresa_id": "uuid",
  "fecha_inicio": "2026-06-01",
  "fecha_fin": "2026-06-07"
}
5.1.2 Trabajadores responden
Paso	Actor	Acción	Sistema
1	Trabajador	Recibe email con link único	Accede a https://app.voxmi.cl/micropulso/{token}
2	Trabajador	Responde 10 preguntas (escala 1-5)	Registra respuestas
3	Trabajador	Envía formulario	Guarda en micropulso_respuesta
Interfaz del trabajador:

text
┌─────────────────────────────────────────────────────────────┐
│  Micropulso - Semana 1 de Junio 2026                        │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  1. En estas dos semanas, recibí comentarios descalificadores│
│     o humillantes en mi lugar de trabajo.                   │
│     ○ Nunca  ○ Casi nunca  ○ A veces  ○ Frecuentemente  ○ Siempre │
│                                                             │
│  2. Mi carga de trabajo es excesiva para el tiempo disponible.│
│     ○ Nunca  ○ Casi nunca  ○ A veces  ○ Frecuentemente  ○ Siempre │
│                                                             │
│  ... (8 preguntas más)                                      │
│                                                             │
│  [Enviar respuestas]                                        │
└─────────────────────────────────────────────────────────────┘
5.1.3 Cierre y cálculo de IEP
Paso	Actor	Acción	Sistema
1	Sistema	Automático (al cumplirse fecha_fin)	Cierra el ciclo
2	Sistema	Calcula medias por dimensión por centro	Agrega respuestas
3	Sistema	Calcula IEP real con pesos CEAL-SM	Guarda en micropulso.iep_calculado
4	Sistema	Actualiza prediction_error (comparación)	Compara IEP_predicho vs IEP_real
API:

http
POST /api/v1/micropulso/{micropulso_id}/cerrar
5.1.4 Actualización de simulación
Paso	Actor	Acción	Sistema
1	Sistema	Recalcula indicadores con IEP_real	Actualiza evolucion_mensual
2	Sistema	Actualiza tendencias y alertas	Refleja en dashboard
5.2 Monitoreo y alertas
5.2.1 Visualización de dashboard
Componentes del dashboard (Capa 3):

Componente	Datos que muestra	Frecuencia actualización
Gráfico evolución 24m	IEP e IGR histórico	Mensual
KPIs	Exposición actual, unidades en alerta	Quincenal
Señales tempranas	F1-F6 activas según dimensiones	Quincenal
Diagnóstico por unidad	IEP, IGR, estado por centro de costo	Quincenal
Dimensiones críticas	6 dimensiones con mayor % riesgo	Quincenal
Distribución por estado	R0-R4 (agentes simulados)	Por simulación
5.2.2 Detección de concentración (DYNOR)
Paso	Actor	Acción	Sistema
1	Sistema	Aplica EWMA sobre serie IEP por centro	Detecta deterioro emergente
2	Sistema	Compara concentración vs promedio org	Si ratio > 1.5 → alerta
3	Sistema	Genera alerta en dashboard	Notifica por email/configuración
Alerta ejemplo:

text
🔴 ALERTA DYNOR - Centro "Operaciones"
   IEP aumentó 35% en las últimas 4 semanas
   Concentración detectada: 2.1x vs promedio organización
   Recomendación: Revisar condiciones en este centro
5.2.3 Generación de alertas
Tipo de alerta	Condición	Acción
DYNOR (concentración)	Ratio > 1.5 por 4 semanas	Email a admin_empresa
Tendencia ascendente	IEP ↑ > 10% por 3 ciclos	Notificación en dashboard
Tasa respuesta baja	< 60% en micropulso	Sugerencia de mejora
Dimensión crítica	> 70% riesgo alto en alguna dim	Señal temprana en dashboard
6. FASE 4: REPORTES Y CIERRE
6.1 Reporte normativo (OAL)
Paso	Actor	Acción	Sistema
1	OAL	Login en portal OAL	Muestra lista de empresas afiliadas
2	OAL	Selecciona empresa y período	Genera reporte normativo
3	Sistema	Exporta PDF con evolución IEP, IGR, dimensiones críticas	Descarga disponible
API:

http
GET /api/v1/reportes/normativo?empresa_id=uuid&periodo=2026-Q2
6.2 Exportación de datos
Formato	Contenido	Uso
CSV	Respuestas de micropulsos (anónimas)	Análisis interno
JSON	Simulaciones completas	Integración con sistemas externos
PDF	Reporte ejecutivo	Presentación a comité
7. Escenario Ejemplo: Empresa "Acme Corp"
7.1 Contexto inicial
Atributo	Valor
Nombre	Acme Corp
Rubro	Servicios
Centros	3 (Operaciones, Ventas, Administración)
Dotación total	195 trabajadores
Fecha onboarding	1 de Junio 2026
7.2 Línea de tiempo
text
Junio 2026 (Semana 1)
├── Onboarding completado
├── Simulación base ejecutada (24 meses)
└── IEP inicial: 2.10 (AMARILLO)

Junio 2026 (Semana 3) - Micropulso #1
├── 10 preguntas enviadas
├── Tasa respuesta: 78%
├── IEP calculado: 2.15 (estable)
└── Sin alertas

Julio 2026 (Semana 1) - Micropulso #2
├── IEP calculado: 2.45 (↑ 14%)
├── Dimensión CT (Carga trabajo): 68% riesgo alto
└── Alerta temprana: "Aumento en exigencias"

Julio 2026 (Semana 3) - Micropulso #3
├── IEP calculado: 2.80 (↑ 33% vs base)
├── Centro "Operaciones": IEP 3.15 (ROJO)
├── DYNOR detecta concentración: ratio 2.2x
└── ALERTA CRÍTICA enviada a admin_empresa

Agosto 2026 (Semana 1)
├── Admin_empresa revisa dashboard
├── Identifica problema en centro Operaciones
├── Activa medidas de intervención
└── Programa reunión con comité

Septiembre 2026
├── IEP comienza a descender
├── Tendencia revertida
└── Reporte normativo generado para OAL
8. Flujo de Datos por Capa
text
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CAPA DE PRESENTACIÓN                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Login     │  │ Dashboard   │  │ Micropulso  │  │  Reportes   │         │
│  │   Page      │  │  Monitoreo  │  │  (Trabaj.)  │  │   OAL       │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
└─────────┼────────────────┼────────────────┼────────────────┼────────────────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CAPA DE API (REST)                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  /auth/login  │  /diagnostico/unidades  │  /micropulso/responder   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CAPA DE SERVICIOS                                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Auth      │  │ Diagnóstico │  │ Micropulso  │  │  Reportes   │         │
│  │  Service    │  │  Service    │  │  Service    │  │  Service    │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
└─────────┼────────────────┼────────────────┼────────────────┼────────────────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CAPA DE REPOSITORIOS                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Usuario    │  │  Evolución  │  │ Micropulso  │  │  Simulación │         │
│  │  Repo       │  │  Repo       │  │  Repo       │  │  Repo       │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
└─────────┼────────────────┼────────────────┼────────────────┼────────────────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           BASE DE DATOS                                     │
│                    PostgreSQL / SQLite (MVP)                                │
└─────────────────────────────────────────────────────────────────────────────┘
9. Matriz de Cobertura de Requisitos
Requisito	Cobertura	Documentado en
Onboarding de empresa	✅	API_REFERENCE
Gestión de centros	✅	API_REFERENCE
Carga de trabajadores	✅	API_REFERENCE
Simulación base	✅	API_REFERENCE
Micropulsos (10 preg/quincena)	✅	API_REFERENCE, especificación_micropulsos
Cálculo de IEP	✅	MODELO_DATOS_ERD
Dashboard monitoreo	✅	MonitoreoInteligente.jsx
Señales tempranas	✅	SenalesTempranas.jsx
DYNOR (concentración)	✅	MT_VoxMi_v3.0_TRL3
Alertas	✅	KNOWN_GAPS
Reportes OAL	✅	API_REFERENCE
Feedback loop (post-MVP)	✅	FEEDBACK_LOOP_ML
Ingesta dual (post-MVP)	✅	INGESTA_DUAL_VoxMi
10. Referencias
API_REFERENCE.md - Endpoints detallados

MODELO_DATOS_ERD.md - Estructura de tablas

especificacion_micropulsos.md - Diseño del instrumento

FEEDBACK_LOOP_ML.md - Recalibración automática

MT_VoxMi_v3.0_TRL3.md - Modelo matemático DYNOR

Fin del documento
"@ | Out-File -FilePath "C:\Users\Usuario.vscode\mvp\docs\technical\CASO_USO_END_TO_END.md" -Encoding utf8