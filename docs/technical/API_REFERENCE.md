@"
# API REFERENCE - VoxMi
## Sistema de Monitoreo de Riesgos Psicosociales

**Versión:** 1.0 (MVP)  
**Fecha:** Junio 2026  
**Estado:** ✅ Estable para MVP - Sujeto a evolución con ingesta dual post-MVP

---

## 1. Visión General

### 1.1 Base URL

| Entorno | URL |
|---------|-----|
| Desarrollo | `http://localhost:8000` |
| Staging | `https://staging.voxmi.cl/api/v1` |
| Producción | `https://api.voxmi.cl/api/v1` |

### 1.2 Autenticación

Todas las solicitudes requieren token JWT en el header:
Authorization: Bearer <access_token>

text

### 1.3 Formato de Respuesta

```json
{
  "success": true,
  "data": { ... },
  "meta": {
    "timestamp": "2026-06-02T10:00:00Z",
    "version": "v1"
  }
}
1.4 Códigos de Error
Código	Descripción
400	Bad Request - Error de validación
401	Unauthorized - Token inválido o expirado
403	Forbidden - Sin permisos
404	Not Found - Recurso no existe
500	Internal Server Error
2. Micropulsos (MVP)
2.1 Parámetros del Micropulso (MVP)
Nota: Los siguientes parámetros corresponden al MVP con solo ingesta activa.
Post-MVP, estos parámetros serán dinámicos según data pasiva (ver sección 7).

Parámetro	Valor MVP	Descripción	Evolución post-MVP
Frecuencia	Quincenal (fija)	Cada 14 días	Permanecerá fija
Preguntas por ciclo	10	Número de preguntas por quincena	Variable (0-8) con data pasiva
Dimensiones cubiertas	12 (100%)	Todas las dimensiones CEAL-SM	100% siempre
Tiempo estimado	3-5 minutos	Por trabajador por ciclo	Se reducirá
Ventana de respuesta	7 días	Para responder	Sin cambios
2.2 Distribución de preguntas por quincena (MVP)
Tipo	Dimensiones	Preguntas	Observación
Agudas (siempre)	VA, EM, CR, VU	4	1 por dimensión
Crónicas (rotativas)	CT, QL, DP, RC	4	2 por quincena (alternan)
Mixtas (rotativas)	TV, CM, IT, CJ	2	1-2 por quincena (alternan)
Total	12	10	
2.3 Ciclo de rotación (6 meses sin repetir ítems)
Mes	Q1	Q2
Mes 1	VA01,EM01,CR01,VU01 + CT01,QL01 + TV01,CM01	VA02,EM02,CR02,VU02 + DP01,RC01 + CJ01,IT01
Mes 2	VA03,EM03,CR03,VU03 + CT02,QL02 + TV02,CM02	VA04,EM04,CR04,VU04 + DP02,RC02 + CJ02,IT02
Mes 3	VA05,EM05,CR05,VU05 + CT03,QL03 + TV03,CM03	VA06,EM06,CR06,VU06 + DP03,RC03 + CJ03,IT03
Mes 4	VA07,EM07,CR07,VU07 + CT04,QL04 + TV04,CM04	VA08,EM08,CR08,VU08 + DP04,RC04 + CJ04,IT04
Mes 5	VA09,EM09,CR09,VU09 + CT05,QL05 + TV05,CM05	VA10,EM10,CR10,VU10 + DP05,RC05 + CJ05,IT05
Mes 6	VA11,EM11,CR11,VU11 + CT06,QL06 + TV06,CM06	VA12,EM12,CR12,VU12 + DP06,RC06 + CJ06,IT06
3. Endpoints de Micropulsos
3.1 Abrir ciclo de micropulso
text
POST /api/v1/micropulso/abrir
Request:

json
{
  "empresa_id": "uuid",
  "centro_costo_id": "uuid",
  "fecha_inicio": "2026-06-01",
  "fecha_fin": "2026-06-07"
}
Response:

json
{
  "success": true,
  "data": {
    "micropulso_id": "uuid",
    "preguntas": [
      {
        "id": "VA01",
        "dimension": "VA",
        "texto": "En estas dos semanas, recibí comentarios descalificadores...",
        "escala": "1-5"
      }
    ],
    "fecha_limite": "2026-06-07",
    "total_preguntas": 10
  }
}
3.2 Responder micropulso (trabajador)
text
POST /api/v1/micropulso/responder/{token}
Request:

json
{
  "respuestas": [
    { "pregunta_id": "VA01", "valor": 2 },
    { "pregunta_id": "EM01", "valor": 3 }
  ]
}
Response:

json
{
  "success": true,
  "data": {
    "micropulso_id": "uuid",
    "respondido": true,
    "fecha_respuesta": "2026-06-02T10:00:00Z"
  }
}
3.3 Cerrar micropulso y calcular IEP
text
POST /api/v1/micropulso/{micropulso_id}/cerrar
Response:

json
{
  "success": true,
  "data": {
    "micropulso_id": "uuid",
    "iep_calculado": 2.45,
    "tasa_respuesta": 72.5,
    "trabajadores_respondieron": 87,
    "trabajadores_totales": 120,
    "estado": "cerrado"
  }
}
3.4 Listar micropulsos de una empresa
text
GET /api/v1/micropulso/empresa/{empresa_id}
Response:

json
{
  "success": true,
  "data": {
    "micropulsos": [
      {
        "id": "uuid",
        "fecha_inicio": "2026-06-01",
        "fecha_fin": "2026-06-07",
        "total_preguntas": 10,
        "tasa_respuesta": 72.5,
        "iep_calculado": 2.45,
        "estado": "cerrado"
      }
    ],
    "total": 12
  }
}
4. Endpoints de Diagnóstico
4.1 Diagnóstico por unidad (centro de costo)
text
GET /api/v1/diagnostico/unidades/{organizacion_id}
Query Parameters:

Parámetro	Tipo	Obligatorio	Descripción
centro_costo_id	UUID	No	Filtrar por centro específico
Response:

json
{
  "success": true,
  "data": {
    "organizacion_id": "uuid",
    "total_unidades": 3,
    "unidades": [
      {
        "centro_id": "uuid",
        "nombre": "Operaciones",
        "dotacion": 120,
        "exposicion": 2.45,
        "presion": 0.35,
        "estado": "R3_SEDIMENTANDO",
        "tendencia": "ASCENDENTE",
        "dimensiones": [
          { "codigo": "CT", "pct_riesgo_alto": 45.2 },
          { "codigo": "VA", "pct_riesgo_alto": 12.3 }
        ]
      }
    ]
  }
}
4.2 Evolución 24 meses
text
GET /api/v1/simulacion/evolucion/{organizacion_id}
Response:

json
{
  "success": true,
  "data": {
    "evolucion": [
      { "mes": 1, "iep": 2.10, "igr": 0.28 },
      { "mes": 2, "iep": 2.25, "igr": 0.30 }
    ]
  }
}
5. Endpoints de Simulación ABM
5.1 Ejecutar simulación
text
POST /api/v1/simulacion/ejecutar
Request:

json
{
  "organizacion_id": "uuid",
  "meses": 24,
  "centro_costo_ids": ["uuid1", "uuid2"]
}
Response:

json
{
  "success": true,
  "data": {
    "simulacion_id": "uuid",
    "estado": "completada",
    "meses_simulados": 24
  }
}
5.2 Obtener estado de simulación
text
GET /api/v1/simulacion/{simulacion_id}
6. Endpoints de Autenticación
6.1 Login
text
POST /api/v1/auth/login
Request:

json
{
  "email": "usuario@empresa.cl",
  "password": "********"
}
Response:

json
{
  "success": true,
  "data": {
    "access_token": "eyJ...",
    "refresh_token": "eyJ...",
    "expires_in": 28800,
    "user": {
      "id": "uuid",
      "email": "usuario@empresa.cl",
      "rol": "admin_empresa",
      "organizacion_id": "uuid"
    }
  }
}
6.2 Refresh token
text
POST /api/v1/auth/refresh
Request:

json
{
  "refresh_token": "eyJ..."
}
6.3 Logout
text
POST /api/v1/auth/logout
7. Evolución Post-MVP (Ingesta Dual)
7.1 Cambios esperados al integrar data pasiva
Componente	MVP (Solo activo)	Post-MVP (Con data pasiva)
Frecuencia	Quincenal fija	Quincenal fija
Preguntas por ciclo	10 fijas	Variable (0-8) según trigger
Selección dimensiones	Todas por rotación	Dinámica por proxy pasivo
IEP	Solo activo	Híbrido (activo + pasivo)
Detección temprana	Solo por micropulso	Leading signals (HR/Compliance)
7.2 Nuevos endpoints post-MVP
Endpoint	Método	Descripción
/api/v1/ingesta/hr/eventos	POST	Recibir eventos HR (ausentismo, rotación)
/api/v1/ingesta/compliance/eventos	POST	Recibir eventos compliance (Karin, denuncias)
/api/v1/feedback/drift/{org_id}	GET	Detectar drift del modelo
/api/v1/feedback/recalibrar/{org_id}	POST	Recalibración automática
7.3 Parámetros variables post-MVP
json
{
  "micropulso_adaptativo": {
    "frecuencia": "quincenal",
    "preguntas_min": 0,
    "preguntas_max": 8,
    "trigger_umbral": 0.4,
    "dimensiones_sin_proxy": ["sentido", "doble_presencia", "estima"]
  }
}
8. WebSockets (Swarm Visual)
8.1 Conexión WebSocket
text
ws://localhost:8000/ws/swarm/{organizacion_id}
8.2 Mensajes
Snapshot de agentes:

json
{
  "type": "snapshot",
  "data": {
    "agentes": [...],
    "total_agentes": 120,
    "mes_actual": 12,
    "iep_global": 2.45
  }
}
Simulación completada:

json
{
  "type": "simulation_complete",
  "data": {
    "mes_final": 24,
    "agentes": [...],
    "total_agentes": 120
  }
}
Comandos (cliente → servidor):

json
{ "command": "pause" }
{ "command": "resume" }
{ "command": "reset" }
9. Resumen de Parámetros Clave
Parámetro	MVP	Post-MVP	Observación
Preguntas/quincena	10 (fijas)	0-8 (variable)	Se reduce con data pasiva
Dimensiones	12	12	Sin cambios
Frecuencia	Quincenal	Quincenal	Sin cambios
IEP cálculo	Activo	Híbrido (α dinámico)	Mejora precisión
Detección	Reactiva	Predictiva (leading)	Mejora temprana
10. Referencias
especificacion_micropulsos.md - Diseño del instrumento

FEEDBACK_LOOP_ML.md - Recalibración automática

INGESTA_DUAL_VoxMi.md - Data pasiva post-MVP

Memoria_Tecnica_TRL3_VoxMi_ABM.md - Modelo matemático

Fin del documento
"@ | Out-File -FilePath "C:\Users\Usuario.vscode\mvp\docs\technical\API_REFERENCE.md" -Encoding utf8