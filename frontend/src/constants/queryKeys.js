export const QK = {
  // Auth
  ME_CONFIG: ['me', 'config'],

  // OAL
  PORTFOLIO_OAL: (oalId) => ['oal', oalId, 'portfolio'],
  ALERTAS_OAL: (oalId) => ['oal', oalId, 'alertas'],

  // Empresa — Perfil
  PERFIL_EMPRESA: (orgId) => ['empresa', orgId, 'perfil'],

  // Sección 1 — Cumplimiento normativo
  CICLO_ESTADO: (orgId) => ['empresa', orgId, 'ciclo'],
  CEAL_RESULTADOS: (orgId) => ['empresa', orgId, 'ceal'],
  COMITE_ESTADO: (orgId) => ['empresa', orgId, 'comite'],
  COMITE_DASHBOARD: (orgId) => ['empresa', orgId, 'comite-dashboard'],
  CUMPLIMIENTO: (orgId) => ['empresa', orgId, 'cumplimiento'],

  // Sección 2 — Diagnóstico por unidad
  DIAGNOSTICO_UNIDADES: (orgId) => ['empresa', orgId, 'diagnostico-unidades'],

  // Sección 3 — Proyección y aprendizaje
  PROYECCION: (orgId) => ['empresa', orgId, 'proyeccion'],
  EVOLUCION_24M: (orgId) => ['empresa', orgId, 'evolucion-24m'],

  // Sección 4 — Gestión: medidas y encuestas
  DIAGNOSTICO_ACCIONES: (orgId) => ['empresa', orgId, 'diagnostico-acciones'],
  MEDIDAS: (orgId) => ['empresa', orgId, 'medidas'],
  MEDIDA_IMPACTO: (medidaId) => ['medida', medidaId, 'impacto'],
  TIMELINE: (orgId) => ['empresa', orgId, 'timeline'],
  ENCUESTA_RESULTADOS: (orgId) => ['empresa', orgId, 'encuesta-resultados'],

  // Sección 5 — Reportabilidad
  EXPEDIENTE: (orgId) => ['empresa', orgId, 'expediente'],
  TRAZABILIDAD: (orgId) => ['empresa', orgId, 'trazabilidad'],

  // Comité
  OBSERVACIONES: (medidaId) => ['observaciones', medidaId],
}