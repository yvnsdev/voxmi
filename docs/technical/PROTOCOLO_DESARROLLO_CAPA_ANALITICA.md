# PROTOCOLO DE DESARROLLO MODULAR: CAPA ANALÍTICA VOXMI

**Versión:** 2.0 (Corregida)  
**Fecha:** Junio 2026  
**Estado:** ✅ Listo para ejecución por agentes  
**Uso:** Cargar una fase a la vez al agente de desarrollo en Continue.  
**Prohibido:** Avanzar a la fase siguiente sin validación local del estado y de la interfaz.

---

## 📚 DOCUMENTACIÓN DE REFERENCIA OBLIGATORIA

| Documento | Contenido | Cuándo consultar |
|-----------|-----------|------------------|
| `docs/technical/API_REFERENCE.md` | Endpoints LIVE y PREDICTIVE | Fases 1, 4 |
| `docs/technical/ANONIMIZACION_Y_COMPLIANCE.md` | Regla N≥10, anonimización | Fase 2 |
| `docs/technical/SWARM_VISUAL.md` | Estado actual del Swarm | Fases 2, 3 |
| `docs/technical/TRAZABILIDAD_FLUJO_DATOS.md` | Flujo de datos completo | Todas |
| `docs/technical/MODELO_DATOS_ERD.md` | Estructura de centros y agentes | Fase 2 |

---

## 🧭 FASE 1: El Orquestador Global y el Estado Unificado (El Cerebro)

### Objetivo
Modificar el contenedor principal (`MonitoreoInteligente.jsx`) para implementar el interruptor maestro de tiempo y contexto sin tocar la lógica visual aún.

### Flujo de Negocio a Resguardar
El estado debe poder conmutar limpiamente entre:
- **LIVE**: Datos reales de micropulsos vía WebSocket
- **PREDICTIVE**: Datos de proyección contrafáctica vía API (`POST /simulacion/proyeccion/{org_id}`)

### Contrato de Código a Implementar

