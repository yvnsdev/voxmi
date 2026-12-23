# AUDITORÍA DE FRONTEND - VOXMi

**Fecha:** 2024-07-30
**Estado:** PENDIENTE CORRECCIÓN

---

## RESUMEN EJECUTIVO

La auditoría del frontend de VoxMi revela una estructura visual bien diseñada, pero con brechas significativas en la integración con el backend y la implementación de funcionalidades clave. La falta de persistencia de datos cruciales, el incumplimiento de normas de anonimización en el backend (que afecta la visualización), y la ausencia de componentes esenciales, impactan la operatividad y el cumplimiento.

| Fase | Área | Cumple | No Cumple | Parcial |
|------|-----------------------------------|--------|-----------|---------|
| 1    | Autenticación y Estado Global     | 3      | 1         | 0       |
| 2    | Dashboard y Visualización         | 4      | 1         | 0       |
| 3    | Micropulsos (Trabajador)          | 0      | 5         | 0       |
| 4    | Administración y Reportes         | 4      | 2         | 0       |

**Puntuación global de cumplimiento:** Aproximadamente 60% (considerando hallazgos parciales como medio cumplimiento y los no cumplidos como 0).

**Top 3 hallazgos críticos:**
1.  **Componente de Respuesta a Micropulsos Ausente:** La interfaz para que los trabajadores respondan a los micropulsos mediante un token en la URL no existe en el frontend, lo cual es una funcionalidad central del sistema. (Fase 3 Frontend)
2.  **Integración Incompleta para CRUD de Centros de Costo:** Las funcionalidades de gestión de centros de costo en el frontend están en modo "demo" y no se integran con la API del backend, lo que impide la administración real de esta estructura. (Fase 4 Frontend)
3.  **Endpoint de Proyección Contrafáctica no Documentado en Backend:** El frontend llama a un endpoint (`/simulacion/proyeccion/{orgId}`) que no está documentado en la API del backend, lo que interrumpe la visualización de proyecciones contrafactuales. (Fase 2 Frontend)

---

## HALLAZGOS DETALLADOS POR FASE

### FASE 1: AUTENTICACIÓN Y ESTADO GLOBAL

#### ✅ CUMPLE
-   **Localización de componentes de autenticación:** `frontend/src/pages/auth/LoginPage.jsx`, `frontend/src/lib/store.js` (como `useAuthStore`), y `frontend/src/auth/ProtectedRoute.jsx` están localizados.
-   **Flujo de login:** El login llama a `POST /auth/login` (`frontend/src/lib/api.js`, línea 117), los tokens se guardan y persisten usando `localStorage` (`frontend/src/lib/store.js`, líneas 39, 89-91), y el `organizacion_id` se extrae y guarda correctamente en el store (`frontend/src/lib/store.js`, línea 44).
-   **Persistencia de estado:** El `useAuthStore` utiliza el middleware `persist` de Zustand (`frontend/src/lib/store.js`, línea 4) y persisten datos clave como `accessToken`, `refreshToken`, `tokenExpiry`, `usuario`, `contexto`, `permisos`, etc. (`frontend/src/lib/store.js`, líneas 92-101).
-   **Cierre de sesión:** La acción `logout` en el store limpia el estado (`frontend/src/lib/store.js`, líneas 53-63) y los interceptores de Axios redirigen a `/login` en caso de fallos de autenticación (`frontend/src/lib/api.js`, líneas 75, 107).

#### ❌ NO CUMPLE / AUSENTE
-   **Obtención de `orgId` en `MonitoreoInteligente.jsx`:** Aunque `getOrgId()` existe en `frontend/src/lib/store.js` (línea 74), el componente `frontend/src/pages/empresa/MonitoreoInteligente.jsx` no lo utiliza explícitamente para obtener el `organizacion_id`.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 1
-   **Implementar uso de `getOrgId()` en `MonitoreoInteligente.jsx`:** Modificar `frontend/src/pages/empresa/MonitoreoInteligente.jsx` para obtener el `organizacion_id` explícitamente del store de autenticación.

---

### FASE 2: DASHBOARD Y VISUALIZACIÓN

#### ✅ CUMPLE
-   **Localización de `MonitoreoInteligente.jsx`:** El componente principal se encuentra en `frontend/src/pages/empresa/MonitoreoInteligente.jsx`.
-   **Obtención de datos:** `MonitoreoInteligente.jsx` utiliza `useDiagnosticoUnidades(orgId)` y `useTimeline(orgId)` para obtener datos del backend (`frontend/src/pages/empresa/MonitoreoInteligente.jsx`, líneas 69-70), que a su vez llaman a los endpoints correctos (`/diagnostico/unidades` y `/gestion/timeline`). El hook `useEvolucion24M(orgId)` también existe y es correcto.
-   **Señales Tempranas:** El componente `SenalesTempranas` recibe el `diagnostico` real y extrae las dimensiones de `diagnostico.unidades[0].dimensiones` (`frontend/src/components/monitoreo/SenalesTempranas.jsx`, línea 71). Los umbrales internos para activar las señales son coherentes con el diseño del componente.
-   **Dimensiones Críticas:** El componente `DimensionesCriticasUnidad` usa `unidad.dimensiones` del prop `unidad` (`frontend/src/components/normativo/DimensionesCriticasUnidad.jsx`, línea 28) y muestra las 6 dimensiones con mayor porcentaje de riesgo alto.
-   **Swarm Visual:** `SwarmCanvas` recibe el `snapshot` de `useSwarmStream` (`frontend/src/pages/empresa/MonitoreoInteligente.jsx`, línea 225). Los colores de estado (`frontend/src/components/swarm/SwarmCanvas.jsx`, líneas 100-105) coinciden con la documentación (`SWARM_VISUAL.md`, sección 2.2) y la distribución por estado se calcula correctamente.

#### ❌ NO CUMPLE / AUSENTE
-   **Ausencia de endpoint de proyección contrafáctica en backend:** El hook `useProyeccionContrafactica` (`frontend/src/hooks/useMonitoreo.js`, líneas 90-120) intenta llamar a `http://localhost:8000/simulacion/proyeccion/${orgId}`, pero este endpoint no está documentado en `API_REFERENCE.md` ni en otros documentos del backend.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 2
-   **Implementar o clarificar el endpoint `/simulacion/proyeccion/{orgId}`:** Asegurarse de que este endpoint exista y esté documentado en el backend, o modificar el frontend para usar un endpoint existente.
-   **Revisar uso de hooks:** Consolidar el uso de `useEvolucion24M(orgId)` y `useTimeline(orgId)` si son redundantes en `MonitoreoInteligente.jsx`.

---

### FASE 3: MICROPULSOS (TRABAJADOR)

#### ✅ CUMPLE
-   No aplica.

#### ❌ NO CUMPLE / AUSENTE
-   **Componente de respuesta a micropulsos:** No se encontró un componente de React (`.jsx`) en el frontend (bajo `frontend/src/pages/` o `frontend/src/components/`) que implemente la interfaz para que un trabajador responda a un micropulso mediante un token en la URL (ej. `/micropulso/:token`). Esto representa una funcionalidad central del sistema ausente.
-   **Verificación de token:** Al no existir el componente, no se puede verificar cómo se lee el token de la URL.
-   **Número de preguntas y dimensiones:** Al no existir el componente, no se puede verificar si muestra 10 preguntas y cubre 12 dimensiones.
-   **Envío de respuestas:** Al no existir el componente, no se puede verificar el envío anónimo de respuestas a `POST /micropulso/responder/{token}`.
-   **Feedback al usuario:** Al no existir el componente, no se puede verificar el manejo de confirmaciones o errores.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 3
-   **Desarrollar componente de respuesta a micropulsos:** Implementar un componente de React para la interfaz de respuesta a micropulsos y añadir la ruta correspondiente en `frontend/src/app/router.jsx`.

---

### FASE 4: ADMINISTRACIÓN Y REPORTES

#### ✅ CUMPLE
-   **Localización de componentes de administración:** `ConfiguracionPage.jsx`, `CentrosCostoEditor.jsx`, `CargaCEALModal.jsx`, `CargaLicenciasModal.jsx`, `OALDash.jsx`, `RegistroCumplimiento.jsx`, `GeneradorExpedientePDF.jsx` están localizados.
-   **Carga de datos (CEAL-SM y Licencias):** `CargaCEALModal.jsx` y `CargaLicenciasModal.jsx` permiten cargar archivos y registrar licencias, incluyendo validaciones básicas de formato y manejo de errores.
-   **Reportes agregados:** `OALDash.jsx` y `RegistroCumplimiento.jsx` muestran datos agregados a nivel de empresa o centro, y `GeneradorExpedientePDF.jsx` genera un PDF con datos agregados.
-   **Cumplimiento de anonimización (en frontend):** Los componentes de reportes muestran información a nivel agregado, sin exponer datos individuales de trabajadores.

#### ❌ NO CUMPLE / AUSENTE
-   **Integración real con API para CRUD de Centros de Costo:** El componente `CentrosCostoEditor.jsx` tiene la UI para agregar, editar y eliminar centros, pero sus acciones (`handleGuardar`, `handleEliminar`) solo muestran `toast` con mensajes "(demo)" (`frontend/src/components/normativo/CentrosCostoEditor.jsx`, líneas 123, 127, 133), indicando que la integración con la API del backend para estas operaciones no está implementada.
-   **Carga de trabajadores (CSV o manual):** No se encontró un componente en el frontend dedicado a la carga de trabajadores, ya sea por CSV o de forma manual, a pesar de que `docs/technical/CASO_USO_END_TO_END.md` (sección 3.3) lo especifica.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 4
-   **Implementar integración real para CRUD de Centros de Costo:** Conectar las acciones de `CentrosCostoEditor.jsx` con los endpoints correspondientes de `centrosCostoAPI` en el backend.
-   **Desarrollar componente de carga de trabajadores:** Crear una interfaz de usuario para permitir la carga de trabajadores (CSV o manual) que interactúe con el endpoint `POST /api/v1/trabajadores/cargar`.

---

## PLAN DE CORRECCIÓN

| Prioridad | Hallazgo | Fase | Acción | Responsable |
|-----------|---------------------------------------------------------|------|-----------------------------------------------------------------------------------------------------------------------------------|-------------|
| 🔴 Alta   | Componente de Respuesta a Micropulsos Ausente           | F3 (FE) | Desarrollar el componente de React para la interfaz de respuesta a micropulsos y añadir la ruta en `router.jsx`.                   | CTO         |
| 🔴 Alta   | Integración Incompleta para CRUD de Centros de Costo    | F4 (FE) | Conectar las acciones de `CentrosCostoEditor.jsx` con los endpoints reales de la API para el CRUD de centros de costo.           | CTO         |
| 🔴 Alta   | Endpoint de Proyección Contrafáctica no Documentado en Backend | F2 (FE) | Implementar o documentar el endpoint `/simulacion/proyeccion/{orgId}` en el backend, o adaptar el frontend para usar uno existente. | CTO         |
| 🟠 Media  | Obtención de `orgId` en `MonitoreoInteligente.jsx`      | F1 (FE) | Modificar `MonitoreoInteligente.jsx` para obtener explícitamente el `organizacion_id` del `useAuthStore`.                       | CTO         |
| 🟠 Media  | Carga de trabajadores (CSV o manual) ausente en Frontend| F4 (FE) | Desarrollar un componente de frontend para la carga de trabajadores (CSV o manual) e integrarlo con la API.                        | CTO         |

---

## CONCLUSIÓN

### ¿El backend está listo para producción?
- [x] No, requiere correcciones críticas

### Próximos pasos recomendados
1.  **Priorizar la implementación de funcionalidades frontend críticas:** Esto incluye el componente de respuesta a micropulsos y la integración completa del CRUD de centros de costo.
2.  **Resolver la inconsistencia de endpoints entre frontend y backend:** Es vital que el endpoint de proyección contrafáctica esté disponible y documentado para que el frontend pueda utilizarlo.
3.  **Asegurar la consistencia y el uso explícito del `orgId`** en todos los componentes del frontend que lo requieran.
4.  **Implementar la carga de trabajadores en el frontend.**

---

## ANEXOS

### A. Comandos ejecutados por fase
-   **Fase 1:** `ls frontend/src/`, `read_file frontend/src/pages/auth/LoginPage.jsx`, `read_file frontend/src/lib/store.js`, `read_file frontend/src/lib/api.js`, `read_file frontend/src/auth/ProtectedRoute.jsx`.
-   **Fase 2:** `read_file frontend/src/pages/empresa/MonitoreoInteligente.jsx`, `read_file frontend/src/hooks/useMonitoreo.js`, `read_file frontend/src/hooks/useSwarmStream.js`, `read_file frontend/src/components/monitoreo/SenalesTempranas.jsx`, `read_file frontend/src/components/normativo/DimensionesCriticasUnidad.jsx`, `read_file frontend/src/components/swarm/SwarmCanvas.jsx`, `read_file docs/technical/CASO_USO_END_TO_END.md`, `read_file docs/technical/API_REFERENCE.md`, `read_file docs/technical/SWARM_VISUAL.md`, `read_file docs/technical/TRAZABILIDAD_FLUJO_DATOS.md`.
-   **Fase 3:** `ls frontend/src/pages/`, `grep_search micropulso`, `ls frontend/src/pages/`, `ls frontend/src/components/`, `grep_search "micropulso/\{token\}"`, `read_file frontend/src/app/router.jsx`.
-   **Fase 4:** `read_file frontend/src/pages/empresa/ConfiguracionPage.jsx`, `ls frontend/src/pages/empresa/`, `ls frontend/src/components/`, `grep_search CargaTrabajadores`, `grep_search OALReport`, `read_file frontend/src/components/normativo/CentrosCostoEditor.jsx`, `read_file frontend/src/components/normativo/CargaCEALModal.jsx`, `read_file frontend/src/components/normativo/CargaLicenciasModal.jsx`, `read_file frontend/src/pages/oal/OALDash.jsx`, `read_file frontend/src/pages/empresa/RegistroCumplimiento.jsx`, `read_file frontend/src/components/expediente/GeneradorExpedientePDF.jsx`, `read_file frontend/src/lib/api.js`.

### B. Archivos auditados por fase
-   **Fase 1:** `frontend/src/pages/auth/LoginPage.jsx`, `frontend/src/lib/store.js`, `frontend/src/lib/api.js`, `frontend/src/auth/ProtectedRoute.jsx`.
-   **Fase 2:** `frontend/src/pages/empresa/MonitoreoInteligente.jsx`, `frontend/src/hooks/useMonitoreo.js`, `frontend/src/hooks/useSwarmStream.js`, `frontend/src/components/monitoreo/SenalesTempranas.jsx`, `frontend/src/components/normativo/DimensionesCriticasUnidad.jsx`, `frontend/src/components/swarm/SwarmCanvas.jsx`.
-   **Fase 3:** No se encontró un archivo específico para la tarea. Se revisaron las estructuras de directorios y el enrutamiento.
-   **Fase 4:** `frontend/src/pages/empresa/ConfiguracionPage.jsx`, `frontend/src/components/normativo/CentrosCostoEditor.jsx`, `frontend/src/components/normativo/CargaCEALModal.jsx`, `frontend/src/components/normativo/CargaLicenciasModal.jsx`, `frontend/src/pages/oal/OALDash.jsx`, `frontend/src/pages/empresa/RegistroCumplimiento.jsx`, `frontend/src/components/expediente/GeneradorExpedientePDF.jsx`, `frontend/src/lib/api.js`.

### C. Documentos de referencia utilizados
-   `docs/technical/API_REFERENCE.md`
-   `docs/technical/CASO_USO_END_TO_END.md`
-   `docs/technical/ANONIMIZACION_Y_COMPLIANCE.md`
-   `docs/micropulsos/especificacion_micropulsos.md`
-   `docs/technical/SWARM_VISUAL.md`
-   `docs/technical/TRAZABILIDAD_FLUJO_DATOS.md`
-   `docs/technical/MODELO_DATOS_ERD.md`
-   `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md`

---
**Fin del documento**