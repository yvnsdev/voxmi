/**
 * DICCIONARIO DE LENGUAJE VOXMI
 * ==============================
 * Contrato de comunicación — VINCULANTE para todo el frontend.
 *
 * REGLA: Ningún texto visible al usuario puede usar los términos
 * de TERMINOS_PROHIBIDOS_EN_UI directamente en el JSX.
 * Siempre importar desde este archivo.
 */

// ─────────────────────────────────────────────
// ESTADOS DE RIESGO (internamente R1-R5)
// ─────────────────────────────────────────────
export const ESTADOS_RIESGO = {
  R1_NORMAL: {
    etiqueta: 'Sin riesgo significativo',
    descripcion: 'El ambiente laboral está en condiciones saludables.',
    descripcion_corta: 'Condiciones saludables',
    color: 'success',
    colorClass: 'text-green-700 bg-green-50 border-green-200',
    accion: null,
    icono: '✓'
  },
  R2_INICIPIENTE: {
    etiqueta: 'Señal de alerta temprana',
    descripcion: 'Se detectan señales iniciales que requieren atención preventiva.',
    descripcion_corta: 'Atención preventiva',
    color: 'warning',
    colorClass: 'text-amber-700 bg-amber-50 border-amber-200',
    accion: 'Revisar las áreas con señal de alerta',
    icono: '!'
  },
  R3_SEDIMENTANDO: {
    etiqueta: 'Riesgo activo',
    descripcion: 'El riesgo psicosocial está aumentando y requiere intervención.',
    descripcion_corta: 'Intervención requerida',
    color: 'warning',
    colorClass: 'text-orange-700 bg-orange-50 border-orange-200',
    accion: 'Implementar las medidas prescritas',
    icono: '▲'
  },
  R4_NORMATIVO: {
    etiqueta: 'Riesgo crítico',
    descripcion: 'Nivel de riesgo que activa la intervención normativa obligatoria.',
    descripcion_corta: 'Acción normativa obligatoria',
    color: 'danger',
    colorClass: 'text-red-700 bg-red-50 border-red-200',
    accion: 'Acción normativa obligatoria — contactar a la OAL',
    icono: '⚠'
  },
  R4_NORMATIVO_CRITICO: {
    etiqueta: 'Riesgo crítico urgente',
    descripcion: 'Nivel de riesgo que requiere acción normativa inmediata.',
    descripcion_corta: 'Acción urgente',
    color: 'danger',
    colorClass: 'text-red-800 bg-red-100 border-red-300',
    accion: 'Acción normativa urgente — contactar a la OAL hoy',
    icono: '🚨'
  },
  R5_RECUPERACION: {
    etiqueta: 'En recuperación',
    descripcion: 'El riesgo está disminuyendo. Continuar con las medidas implementadas.',
    descripcion_corta: 'Mejora en curso',
    color: 'info',
    colorClass: 'text-blue-700 bg-blue-50 border-blue-200',
    accion: 'Continuar y verificar las medidas en curso',
    icono: '↓'
  },
  ESTADO_NO_CLASIFICADO: {
    etiqueta: 'Sin información suficiente',
    descripcion: 'No hay datos suficientes para determinar el estado de riesgo.',
    descripcion_corta: 'Sin datos',
    color: 'neutral',
    colorClass: 'text-gray-600 bg-gray-50 border-gray-200',
    accion: 'Aplicar el cuestionario CEAL-SM',
    icono: '?'
  }
}

// ─────────────────────────────────────────────
// TENDENCIAS
// ─────────────────────────────────────────────
export const TENDENCIAS = {
  ASCENDENTE: {
    etiqueta: 'está aumentando',
    etiqueta_corta: 'Aumentando',
    icono: '↑',
    colorClass: 'text-red-600'
  },
  DESCENDENTE: {
    etiqueta: 'está disminuyendo',
    etiqueta_corta: 'Disminuyendo',
    icono: '↓',
    colorClass: 'text-green-600'
  },
  ESTABLE: {
    etiqueta: 'se mantiene estable',
    etiqueta_corta: 'Estable',
    icono: '→',
    colorClass: 'text-gray-500'
  }
}

// ─────────────────────────────────────────────
// DIMENSIONES CEAL-SM
// ─────────────────────────────────────────────
export const DIMENSIONES = {
  CT: 'Carga de trabajo',
  EM: 'Exigencias emocionales',
  DP: 'Desarrollo profesional',
  RC: 'Reconocimiento',
  CR: 'Conflicto de rol',
  QL: 'Calidad del liderazgo',
  CM: 'Compañerismo',
  IT: 'Seguridad laboral',
  TV: 'Equilibrio trabajo-vida',
  CJ: 'Confianza y justicia',
  VU: 'Vulnerabilidad',
  VA: 'Violencia y acoso'
}

export const getNombreDimension = (codigo) => DIMENSIONES[codigo] || codigo

// ─────────────────────────────────────────────
// ESTADOS DE MEDIDAS
// ─────────────────────────────────────────────
export const ESTADOS_MEDIDA = {
  propuesta:  { etiqueta: 'Propuesta',           colorClass: 'text-gray-600 bg-gray-50' },
  prescrita:  { etiqueta: 'Pendiente de inicio', colorClass: 'text-blue-600 bg-blue-50' },
  ejecucion:  { etiqueta: 'En ejecución',        colorClass: 'text-amber-600 bg-amber-50' },
  verificada: { etiqueta: 'Verificada',          colorClass: 'text-green-600 bg-green-50' },
  cerrada:    { etiqueta: 'Cerrada',             colorClass: 'text-gray-400 bg-gray-50' },
  vencida:    { etiqueta: 'Vencida sin verificar', colorClass: 'text-red-600 bg-red-50' }
}

// ─────────────────────────────────────────────
// ETAPAS DEL CICLO DE VIGILANCIA
// ─────────────────────────────────────────────
export const ETAPAS_CICLO = [
  { numero: 1, nombre: 'Constitución del Comité de Aplicación', descripcion: 'Formar el comité paritario que liderará el proceso de vigilancia', normativa: 'Protocolo MINSAL 2022' },
  { numero: 2, nombre: 'Planificación de la aplicación', descripcion: 'Definir las unidades de análisis y comunicar el proceso', normativa: 'Manual SUSESO' },
  { numero: 3, nombre: 'Aplicación del cuestionario CEAL-SM', descripcion: 'Aplicar el cuestionario oficial y procesar los resultados', normativa: 'Manual SUSESO / SUSESO 2023' },
  { numero: 4, nombre: 'Análisis participativo', descripcion: 'Realizar grupos de discusión para analizar los resultados', normativa: 'Protocolo MINSAL 2022' },
  { numero: 5, nombre: 'Prescripción de medidas', descripcion: 'La OAL prescribe las medidas de intervención según los resultados', normativa: 'Protocolo MINSAL 2022' },
  { numero: 6, nombre: 'Implementación y seguimiento de medidas', descripcion: 'Ejecutar las medidas y verificar su avance en los plazos definidos', normativa: 'Protocolo MINSAL 2022' },
  { numero: 7, nombre: 'Verificación y evaluación del ciclo', descripcion: 'Verificar el cumplimiento y evaluar los resultados del ciclo', normativa: 'Protocolo MINSAL 2022' }
]

// ─────────────────────────────────────────────
// PERFILES DE EMPRESA
// ─────────────────────────────────────────────
export const PERFILES_EMPRESA = {
  A: { label: 'Ciclo activo', descripcion: 'El proceso de vigilancia está en ejecución', colorClass: 'text-green-700 bg-green-50', primer_paso: null },
  B: { label: 'Diagnóstico realizado', descripcion: 'El diagnóstico está completo. Faltan las medidas de intervención', colorClass: 'text-blue-700 bg-blue-50', primer_paso: 'La OAL debe prescribir las medidas de intervención' },
  C: { label: 'Comité activo', descripcion: 'El comité está constituido. Falta aplicar el cuestionario CEAL-SM', colorClass: 'text-amber-700 bg-amber-50', primer_paso: 'Cargar los resultados del cuestionario CEAL-SM' },
  D: { label: 'Inicio del proceso', descripcion: 'La organización aún no ha iniciado el proceso de vigilancia', colorClass: 'text-gray-600 bg-gray-50', primer_paso: 'Constituir el Comité de Aplicación' },
  E: { label: 'Nuevo ciclo', descripcion: 'La organización inicia su segundo ciclo de vigilancia', colorClass: 'text-purple-700 bg-purple-50', primer_paso: null }
}

// ─────────────────────────────────────────────
// ESTADOS DE CUMPLIMIENTO
// ─────────────────────────────────────────────
export const ESTADOS_CUMPLIMIENTO = {
  CUMPLE: { etiqueta: 'Al día', descripcion: 'La organización está al día con sus obligaciones de vigilancia', colorClass: 'text-green-700', bgClass: 'bg-green-50 border-green-200' },
  PARCIAL: { etiqueta: 'Obligaciones pendientes', descripcion: 'La organización tiene obligaciones pendientes que deben regularizarse', colorClass: 'text-amber-700', bgClass: 'bg-amber-50 border-amber-200' },
  INCUMPLE: { etiqueta: 'Incumplimiento normativo', descripcion: 'La organización presenta incumplimientos que requieren acción inmediata', colorClass: 'text-red-700', bgClass: 'bg-red-50 border-red-200' }
}

// ─────────────────────────────────────────────
// TIPOS DE OBSERVACIÓN DEL COMITÉ
// ─────────────────────────────────────────────
export const TIPOS_OBSERVACION = {
  consulta: 'Consulta',
  observacion: 'Observación',
  solicitud_reunion: 'Solicitar reunión'
}

// ─────────────────────────────────────────────
// REFERENTES DE ENCUESTA DE SEGUIMIENTO
// ─────────────────────────────────────────────
export const REFERENTES_ENCUESTA = {
  medidas_activas: {
    etiqueta: 'Medidas de intervención activas',
    descripcion: 'Comparado con las dimensiones donde hay medidas en ejecución',
    necesita_advertencia: false
  },
  ceal_propio: {
    etiqueta: 'Diagnóstico CEAL-SM propio',
    descripcion: null,
    necesita_advertencia: false
  },
  benchmark_sectorial: {
    etiqueta: 'Referencia nacional CEAL-SM 2023',
    descripcion: 'Distribución nacional CEAL-SM 2023 (N=768.505 trabajadores). Misma referencia que utiliza SUSESO para sus umbrales normativos.',
    necesita_advertencia: true,
    texto_advertencia: 'Para obtener una comparación específica de su organización, aplique el cuestionario CEAL-SM.'
  }
}

// ─────────────────────────────────────────────
// TÉRMINOS PROHIBIDOS EN LA INTERFAZ
// ─────────────────────────────────────────────
export const TERMINOS_PROHIBIDOS_EN_UI = [
  'IEP', 'IGR', 'IRC', 'IRA', 'ABM', 'micropulso',
  'R1_', 'R2_', 'R3_', 'R4_', 'R5_',
  'p_base', 'alpha0', 'DYNOR', 'ICV', 'pesos_iep', 'SimuladorOrganizacion'
]

export const verificarTextoUI = (texto) => {
  if (import.meta.env.DEV) {
    TERMINOS_PROHIBIDOS_EN_UI.forEach(termino => {
      if (texto.includes(termino)) {
        console.warn(`⚠️ Término técnico detectado en UI: "${termino}" en "${texto}"`)
      }
    })
  }
  return texto
}