# ANONIMIZACIÓN Y COMPLIANCE - VOXMI

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Propósito:** Documentar las reglas de anonimización y cumplimiento normativo chileno  
**Estado:** ✅ Completo - Cierra gap crítico de compliance

---

## 1. MARCO NORMATIVO APLICABLE EN CHILE

| Norma | Alcance | Implicancia para VoxMi |
|-------|---------|------------------------|
| **Ley 19.628** (Protección de Datos Personales) | Toda persona natural tiene derecho a la protección de sus datos | VoxMi debe garantizar que los datos individuales no sean identificables en salidas |
| **Ley 21.719** (Protección de Datos Personales - Modernización) | Crea la Agencia de Protección de Datos Personales | Obligación de anonimización irreversible |
| **Ley 21.643** (Ley Karin) | Protocolo de acoso laboral, sexual y violencia | Datos de denuncias tienen protección especial |
| **CEAL-SM SUSESO** | Protocolo de vigilancia de riesgos psicosociales | Exige agregación por unidad de análisis (N ≥ 10) |
| **Decreto Supremo N° 40/2025** | Modifica reglamento Ley 16.744 | Refuerza obligaciones de confidencialidad |

---

## 2. PRINCIPIO FUNDAMENTAL DE ANONIMIZACIÓN

> **VoxMi es un Gemelo Digital Organizacional, NO un rastreador individual.**
>
> **Ningún dato de salida del sistema debe permitir identificar a un trabajador específico.**

### 2.1 Definición de anonimización según estándar chileno

| Nivel | Descripción | Aplicación en VoxMi |
|-------|-------------|---------------------|
| **Datos identificables** | RUN, email, nombre, teléfono | ❌ Solo en ingesta, se anonimizan inmediatamente |
| **Datos seudonimizados** | Hash reversible con clave | ❌ No aceptable (riesgo legal) |
| **Datos anonimizados** | Hash irreversible + Salt + Agregación | ✅ **REQUERIDO** |

---

## 3. MECANISMO DE ANONIMIZACIÓN

### 3.1 Generación de hash_id

```python
import hashlib
import secrets

# Cada organización tiene su propio Salt único (generado al onboarding)
org_salt = secrets.token_hex(32)  # 64 caracteres hexadecimales

# Generación del hash_id del trabajador
def generate_hash_id(email: str, org_salt: str) -> str:
    """
    Genera un hash_id irreversible para el trabajador.
    
    Args:
        email: Email del trabajador (identificador único)
        org_salt: Salt secreto de la organización
    
    Returns:
        hash_id: SHA256(email + org_salt) - irreversible sin conocer el Salt
    """
    combined = email + org_salt
    return hashlib.sha256(combined.encode()).hexdigest()
Seguridad del Salt:

Generado automáticamente al crear la organización

Almacenado en tabla organizacion.columna_salt (nunca expuesto en API)

Rotación anual opcional (requiere re-hasheo)

3.2 Regla de Agregación por Centro de Costo
python
def aggregate_by_centro(centro_id: str, respuestas: List[dict]) -> dict:
    """
    Agrega respuestas por centro de costo, garantizando N mínimo.
    
    Reglas:
    1. Si N ≥ 10 → agregar normalmente
    2. Si 3 ≤ N < 10 → fusionar jerárquicamente con centro superior
    3. Si N < 3 → excluir del análisis (datos insuficientes)
    """
    n_respuestas = len(respuestas)
    
    if n_respuestas >= 10:
        return calcular_agregado(respuestas)
    elif n_respuestas >= 3:
        # Fusionar con centro superior (ej. dirección regional)
        return fusionar_con_centro_superior(centro_id, respuestas)
    else:
        # Datos insuficientes, no se incluye en análisis
        return None
3.3 Jerarquía de Fusión
text
Nivel 0: Centro de costo específico (N ≥ 10)
    ↓ si N < 10
Nivel 1: Gerencia o Dirección que agrupa múltiples centros
    ↓ si N < 10
Nivel 2: Regional o Subgerencia
    ↓ si N < 10
Nivel 3: Organización completa (agregación segura)
4. MAPA DE DATOS SEGÚN NIVEL DE AGREGACIÓN
Tipo de dato	Nivel de agregación	¿Anonimizado?	¿Exportable?
Email / RUN del trabajador	Individual (solo ingesta)	✅ hasheado	❌ Nunca
Respuestas micropulso	Por centro (N ≥ 10)	✅	✅
IEP por trabajador	Nunca se calcula	N/A	N/A
IEP por centro	Centro (N ≥ 10)	✅	✅
Dimensiones críticas	Centro (N ≥ 10)	✅	✅
Alertas DYNOR	Centro (N ≥ 10)	✅	✅
Datos HR (ausentismo)	Centro (N ≥ 10) o agregado	✅	✅ (post-MVP)
Datos Compliance	Centro (N ≥ 10) o agregado	✅	✅ (post-MVP)
5. TABLAS DE BASE DE DATOS Y ANONIMIZACIÓN
sql
-- Tabla de organización con Salt (nunca expuesto)
CREATE TABLE organizacion (
    id UUID PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    salt VARCHAR(64) NOT NULL UNIQUE,  -- Secreto por organización
    -- ... otros campos
);

-- Tabla de trabajador (datos anonimizados)
CREATE TABLE trabajador (
    id UUID PRIMARY KEY,
    organizacion_id UUID NOT NULL,
    centro_costo_id UUID NOT NULL,
    hash_id VARCHAR(64) UNIQUE NOT NULL,  -- SHA256(email + org_salt)
    -- ❌ NO almacenar: email, RUN, nombre, teléfono
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);
6. RESTRICCIONES DE EXPORTACIÓN
Formato de salida	¿Permite datos individuales?	Restricción
Dashboard (UI)	❌ No	Solo agregados por centro
Reporte PDF	❌ No	Solo agregados por centro
CSV/JSON (API)	❌ No	Solo agregados por centro
CSV (debug interno)	⚠️ Sí	Solo con autorización expresa, nunca en producción
WebSocket (Swarm)	❌ No	Agentes son simulados, no reales
7. PROTOCOLO PARA EVENTOS COMPLIANCE (Post-MVP)
7.1 Datos de denuncias (Ley Karin)
python
def procesar_evento_compliance(evento: dict) -> dict:
    """
    Procesa eventos de compliance con protección especial.
    
    Reglas:
    1. Nunca almacenar denunciante individual
    2. Solo agregar por centro de costo
    3. Si N_denuncias < 3 por centro, no reportar (anonimización de pocos casos)
    """
    centro_id = evento.get('centro_costo_id')
    n_denuncias_centro = contar_denuncias_centro(centro_id, periodo)
    
    if n_denuncias_centro >= 3:
        return {
            "centro_id": centro_id,
            "n_denuncias": n_denuncias_centro,
            "tipo_riesgo": "alta" if n_denuncias_centro > 5 else "media"
        }
    else:
        # No reportar para evitar identificación de involucrados
        return None
7.2 Umbrales de reporte compliance
Tipo de evento	N mínimo para reporte	Justificación
Denuncias canal ética	3 por centro	Evita identificar al denunciante
Activaciones Ley Karin	1 por centro (evento público)	El proceso formal ya es conocido
Sanciones disciplinarias	3 por centro	Evita identificar al sancionado
Accidentes laborales	3 por centro (o 1 si es grave)	Gravedad prima sobre anonimización
8. CHECKLIST DE AUDITORÍA DE COMPLIANCE
#	Verificación	Documento de referencia	Estado
1	¿Salt por organización es único y secreto?	organizacion.salt	✅ Implementar
2	¿Ningún endpoint devuelve hash_id?	API_REFERENCE.md	✅
3	¿Ninguna tabla almacena email/RUN?	MODELO_DATOS_ERD.md	✅
4	¿Regla N ≥ 10 aplicada en agregaciones?	Este documento	⚠️ Validar en código
5	¿Fusión jerárquica implementada para N < 10?	Este documento	⚠️ Validar en código
6	¿Exportaciones bloquean datos < centro?	ESTRATEGIA_DESPLIEGUE.md	⚠️ Validar
7	¿Consentimiento informado para ML?	Estudio_Tecnico_Juridico_VoxMi.md	✅ Documentado
8	¿Base legal para tratamiento de datos?	Informe_Legal_Viabilidad_VoxMi.md	✅ Documentado
9. RESPONSABILIDADES
Rol	Responsabilidad en compliance
CDO Agent	Validar que las agregaciones cumplan N ≥ 10. Bloquear salidas que violen anonimización
CTO Agent	Implementar hasheo con Salt. Garantizar que ningún endpoint exponga datos individuales
Admin Empresa	Gestionar el consentimiento de trabajadores. No acceder a datos individuales
10. REFERENCIAS
Documento	Relación
MODELO_DATOS_ERD.md	Estructura de tablas con anonimización
TRAZABILIDAD_FLUJO_DATOS.md	Flujo completo con fase de anonimización
Estudio_Tecnico_Juridico_VoxMi.md	Base legal para tratamiento de datos
Informe_Legal_Viabilidad_VoxMi.md	Análisis de cumplimiento normativo
INGESTA_DUAL_VoxMi.md	Anonimización en datos HR/Compliance
Fin del documento