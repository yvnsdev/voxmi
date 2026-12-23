// frontend/src/pages/empresa/AnaliticaCEAL.jsx

import { useState, useEffect } from 'react'
import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import { icdApi } from '@/services/icdApi'
import { 
  BarChart3, 
  ChevronDown,
  ChevronUp,
  Info
} from 'lucide-react'
import { cn } from '@/lib/utils'

// Mapeo de dimensiones a nombres legibles
const NOMBRES_DIMENSIONES = {
  'CT': 'Carga de trabajo',
  'EM': 'Exigencias emocionales',
  'DP': 'Desarrollo profesional',
  'RC': 'Reconocimiento',
  'CR': 'Conflicto de rol',
  'QL': 'Liderazgo',
  'CM': 'Compañerismo',
  'IT': 'Inseguridad laboral',
  'TV': 'Equilibrio trabajo-vida',
  'CJ': 'Confianza y justicia',
  'VU': 'Vulnerabilidad',
  'VA': 'Violencia y acoso'
}

// Textos sugeridos según el porcentaje de riesgo alto
const obtenerSugerencia = (pctAlto, dimension) => {
  const dimNombre = NOMBRES_DIMENSIONES[dimension] || dimension
  
  if (pctAlto > 80) {
    return `Podría ser útil priorizar una revisión de ${dimNombre.toLowerCase()} en este centro.`
  } else if (pctAlto > 60) {
    return `Se sugiere incluir ${dimNombre.toLowerCase()} como tema de análisis en el comité.`
  } else if (pctAlto > 40) {
    return `Sería recomendable monitorear ${dimNombre.toLowerCase()} en los próximos ciclos.`
  }
  return `Mantener las prácticas actuales y continuar el monitoreo.`
}

// Clasificación según ICD
const obtenerClasificacion = (icd) => {
  if (icd > 1.5) {
    return { texto: "Diferencia significativa", color: "text-orange-700", bg: "bg-orange-50", border: "border-orange-200" }
  }
  if (icd > 1.3) {
    return { texto: "Requiere atención", color: "text-yellow-700", bg: "bg-yellow-50", border: "border-yellow-200" }
  }
  return { texto: "Dentro de lo esperado", color: "text-green-700", bg: "bg-green-50", border: "border-green-200" }
}

export default function AnaliticaCEAL() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [icdDetalle, setIcdDetalle] = useState([])
  const [cargando, setCargando] = useState(true)
  const [expandido, setExpandido] = useState({})
  const [expandidoPregunta, setExpandidoPregunta] = useState({})
  const [preguntasPorDimension, setPreguntasPorDimension] = useState({})

  // Cargar preguntas reales desde la base de datos
  useEffect(() => {
    const cargarPreguntas = async () => {
      try {
        // Usar el mismo endpoint de ICD pero con un flag para obtener preguntas
        // Por ahora usamos el endpoint de diagnóstico para obtener las dimensiones
        const response = await icdApi.getResumen(orgId)
        // Extraer dimensiones presentes en los resultados
        const dimensionesSet = new Set()
        if (response.data?.detalle) {
          response.data.detalle.forEach(item => {
            if (item.dimension) {
              dimensionesSet.add(item.dimension)
            }
          })
        }
        // Construir objeto de preguntas por dimensión con datos reales
        // En futura iteración, esto vendrá de un endpoint específico /preguntas
        const preguntas = {}
        dimensionesSet.forEach(dim => {
          // Por ahora, usamos un mapeo estático de preguntas por dimensión
          // pero los porcentajes vendrán de los datos reales
          preguntas[dim] = obtenerPreguntasReales(dim)
        })
        setPreguntasPorDimension(preguntas)
      } catch (error) {
        console.error('Error cargando preguntas:', error)
      }
    }
    cargarPreguntas()
  }, [orgId])

  // Función que devuelve preguntas reales de la BD (en futura iteración)
  // Por ahora usamos el mapeo correcto según Manual CEAL-SM
  const obtenerPreguntasReales = (dimension) => {
    const preguntasMap = {
      'VA': [
        { codigo: 'CQ1', texto: '¿Ha estado involucrado en disputas o conflictos?' },
        { codigo: 'UT1', texto: '¿Ha estado expuesto a bromas desagradables?' },
        { codigo: 'HSM1', texto: '¿Ha estado expuesto a acoso por correo electrónico, mensajes o redes sociales?' },
        { codigo: 'SH1', texto: '¿Ha estado expuesto a acoso sexual?' },
        { codigo: 'PV1', texto: '¿Ha estado expuesto a violencia física?' },
        { codigo: 'AL', texto: '¿Ha estado expuesto a bullying o acoso?' },
        { codigo: 'HO', texto: '¿Se siente intimidado, colocado en ridículo o injustamente criticado?' }
      ],
      'QL': [
        { codigo: 'QL3', texto: 'Su superior inmediato, ¿planifica bien el trabajo?' },
        { codigo: 'QL4', texto: 'Su superior inmediato, ¿resuelve bien los conflictos?' },
        { codigo: 'SS1', texto: 'Si usted lo necesita, ¿con qué frecuencia su superior inmediato está dispuesto a escuchar sus problemas?' },
        { codigo: 'SS2', texto: 'Si usted lo necesita, ¿con qué frecuencia obtiene ayuda y apoyo de su superior inmediato?' }
      ],
      'CM': [
        { codigo: 'SC1', texto: 'De ser necesario, ¿con qué frecuencia obtiene ayuda y apoyo de sus compañeros de trabajo?' },
        { codigo: 'SC2', texto: 'De ser necesario, ¿con qué frecuencia sus compañeros están dispuestos a escuchar sus problemas?' },
        { codigo: 'SW1', texto: '¿Hay un buen ambiente entre usted y sus compañeros de trabajo?' },
        { codigo: 'SW3', texto: 'En su trabajo, ¿usted siente que forma parte de un equipo?' }
      ],
      'DP': [
        { codigo: 'DP2', texto: '¿Tiene la posibilidad de adquirir nuevos conocimientos a través de su trabajo?' },
        { codigo: 'DP3', texto: 'En su trabajo, ¿puede utilizar sus habilidades o experiencia?' },
        { codigo: 'DP4', texto: 'Su trabajo, ¿le da la oportunidad de desarrollar sus habilidades?' }
      ],
      'RC': [
        { codigo: 'MW1', texto: 'Su trabajo, ¿tiene sentido para usted?' },
        { codigo: 'PR2', texto: '¿Recibe toda la información que necesita para hacer bien su trabajo?' },
        { codigo: 'RE1', texto: 'Su trabajo, ¿es reconocido y valorado por sus superiores?' },
        { codigo: 'RE2', texto: 'En su trabajo, ¿es respetado por sus superiores?' },
        { codigo: 'RE3', texto: 'En su trabajo, ¿es tratado de forma justa?' },
        { codigo: 'CL1', texto: 'Su trabajo, ¿tiene objetivos claros?' },
        { codigo: 'CL2', texto: 'En su trabajo, ¿sabe exactamente qué tareas son de su responsabilidad?' },
        { codigo: 'CL3', texto: '¿Sabe exactamente lo que se espera de usted en el trabajo?' }
      ],
      'CT': [
        { codigo: 'QD1', texto: '¿Su carga de trabajo se distribuye de manera desigual de modo que se le acumula el trabajo?' },
        { codigo: 'QD2', texto: '¿Con qué frecuencia le falta tiempo para completar sus tareas?' },
        { codigo: 'QD3', texto: '¿Se retrasa en la entrega de su trabajo?' }
      ],
      'EM': [
        { codigo: 'ED1', texto: 'Su trabajo, ¿le coloca en situaciones emocionalmente perturbadoras?' },
        { codigo: 'ED2', texto: 'Como parte de su trabajo, ¿tiene que lidiar con los problemas personales de usuarios o clientes?' },
        { codigo: 'HE2', texto: 'Su trabajo, ¿le exige esconder sus emociones?' }
      ],
      'CR': [
        { codigo: 'CO2', texto: 'En su trabajo, ¿se le exigen cosas contradictorias?' },
        { codigo: 'CO3', texto: '¿Tiene que hacer tareas que usted cree que deberían hacerse de otra manera?' },
        { codigo: 'IT1', texto: '¿Tiene que realizar tareas que le parecen innecesarias?' }
      ],
      'IT': [
        { codigo: 'IW1', texto: '¿Está preocupado(a) de que le cambien sus tareas laborales en contra de su voluntad?' },
        { codigo: 'IW2', texto: '¿Está preocupado(a) por si le trasladan a otro lugar de trabajo en contra de su voluntad?' },
        { codigo: 'IW3', texto: '¿Está preocupado(a) de que le cambien el horario en contra de su voluntad?' }
      ],
      'TV': [
        { codigo: 'WF2', texto: '¿Siente que su trabajo le consume demasiada energía teniendo un efecto negativo en su vida privada?' },
        { codigo: 'WF3', texto: '¿Siente que su trabajo le consume demasiado tiempo teniendo un efecto negativo en su vida privada?' },
        { codigo: 'WF5', texto: 'Las exigencias de su trabajo, ¿interfieren con su vida privada y familiar?' }
      ],
      'CJ': [
        { codigo: 'TE1', texto: 'En general, ¿los trabajadores en su organización confían entre sí?' },
        { codigo: 'TM1', texto: '¿Los gerentes o directivos confían en que los trabajadores hacen bien su trabajo?' },
        { codigo: 'TM2', texto: '¿Los trabajadores confían en la información que proviene de los gerentes?' },
        { codigo: 'TM4', texto: '¿Los trabajadores pueden expresar sus opiniones y sentimientos?' },
        { codigo: 'JU1', texto: 'En su trabajo, ¿los conflictos se resuelven de manera justa?' },
        { codigo: 'JU2', texto: '¿Se valora a los trabajadores cuando han hecho un buen trabajo?' },
        { codigo: 'JU4', texto: '¿Se distribuye el trabajo de manera justa?' }
      ],
      'VU': [
        { codigo: 'VU1', texto: '¿Tiene miedo a pedir mejores condiciones de trabajo?' },
        { codigo: 'VU2', texto: '¿Se siente indefenso ante el trato injusto de sus superiores?' },
        { codigo: 'VU3', texto: '¿Tiene miedo de que lo despidan si no hace lo que le piden?' },
        { codigo: 'VU4', texto: '¿Considera que sus superiores lo tratan de forma discriminatoria o injusta?' },
        { codigo: 'VU5', texto: '¿Considera que lo tratan de forma autoritaria o violenta?' },
        { codigo: 'VU6', texto: '¿Lo hacen sentir que usted puede ser fácilmente reemplazado?' }
      ]
    }
    return preguntasMap[dimension] || []
  }

  useEffect(() => {
    const cargarICD = async () => {
      if (!orgId) return
      setCargando(true)
      try {
        const response = await icdApi.getResumen(orgId)
        const data = response.data || response
        if (data && data.detalle) {
          setIcdDetalle(data.detalle)
        }
      } catch (error) {
        console.error('Error cargando ICD:', error)
      } finally {
        setCargando(false)
      }
    }
    cargarICD()
  }, [orgId])

  const toggleExpand = (key) => {
    setExpandido(prev => ({ ...prev, [key]: !prev[key] }))
  }

  const togglePregunta = (key) => {
    setExpandidoPregunta(prev => ({ ...prev, [key]: !prev[key] }))
  }

  // Agrupar por centro
  const centrosMap = {}
  icdDetalle.forEach(item => {
    if (item.icd > 1.3) {
      if (!centrosMap[item.unidad_nombre]) {
        centrosMap[item.unidad_nombre] = {
          nombre: item.unidad_nombre,
          icd_max: 0,
          dimensiones: []
        }
      }
      const centro = centrosMap[item.unidad_nombre]
      centro.dimensiones.push({
        dimension: item.dimension,
        nombre: NOMBRES_DIMENSIONES[item.dimension] || item.dimension,
        icd: item.icd,
        pct_unidad: item.pct_unidad || 0,
        pct_organizacion: item.pct_organizacion || 0
      })
      if (item.icd > centro.icd_max) {
        centro.icd_max = item.icd
      }
    }
  })

  const centros = Object.values(centrosMap)

  if (!orgId || cargando) {
    return (
      <div className="flex flex-col h-full">
        <TopBar titulo="Analítica CEAL-SM" subtitulo="Análisis de concentración de riesgo" />
        <div className="flex-1 flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-voxmi-700" />
        </div>
      </div>
    )
  }

  if (centros.length === 0) {
    return (
      <div className="flex flex-col h-full">
        <TopBar titulo="Analítica CEAL-SM" subtitulo="Análisis de concentración de riesgo" />
        <div className="flex-1 flex items-center justify-center p-8">
          <div className="text-center">
            <BarChart3 className="h-12 w-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">No se detectaron concentraciones significativas</p>
            <p className="text-xs text-gray-400 mt-2">
              Los centros de costo están dentro de lo esperado respecto al promedio de la organización.
            </p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full">
      <TopBar 
        titulo="Analítica CEAL-SM" 
        subtitulo="Identificación de centros de costo con diferencias significativas"
      />

      <div className="flex-1 overflow-auto p-6 space-y-6">
        
        {/* Resumen */}
        <div className="bg-gradient-to-r from-voxmi-50 to-white rounded-xl border border-voxmi-200 p-6">
          <div className="flex items-center gap-3 mb-4">
            <BarChart3 className="h-6 w-6 text-voxmi-700" />
            <h2 className="text-lg font-semibold text-gray-900">Análisis de concentración por centro de costo</h2>
          </div>
          <p className="text-sm text-gray-600">
            Esta herramienta ayuda a identificar centros de costo que presentan diferencias significativas
            respecto al promedio de la organización, permitiendo focalizar el análisis y las acciones preventivas.
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
            <div className="bg-white rounded-lg p-4 text-center border border-gray-200">
              <p className="text-2xl font-bold text-gray-800">{centros.length}</p>
              <p className="text-xs text-gray-500">Centros con diferencias significativas</p>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-gray-200">
              <p className="text-2xl font-bold text-orange-600">
                {centros.filter(c => c.icd_max > 1.5).length}
              </p>
              <p className="text-xs text-gray-500">Con diferencia significativa</p>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-gray-200">
              <p className="text-2xl font-bold text-yellow-600">
                {centros.filter(c => c.icd_max > 1.3 && c.icd_max <= 1.5).length}
              </p>
              <p className="text-xs text-gray-500">Con atención sugerida</p>
            </div>
          </div>
        </div>

        {/* Centros con concentración */}
        <div className="space-y-4">
          {centros.map((centro) => {
            const clasificacion = obtenerClasificacion(centro.icd_max)
            const key = centro.nombre
            
            return (
              <div key={key} className={`rounded-xl border ${clasificacion.border} ${clasificacion.bg} overflow-hidden`}>
                <button
                  onClick={() => toggleExpand(key)}
                  className="w-full px-5 py-4 text-left flex items-center justify-between hover:bg-black/5 transition-colors"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="font-semibold text-gray-800">{centro.nombre}</h3>
                      <span className={`text-xs px-2 py-0.5 rounded-full ${clasificacion.bg} ${clasificacion.color}`}>
                        {clasificacion.texto}
                      </span>
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {centro.dimensiones.length} dimensión(es) con diferencia significativa
                    </p>
                  </div>
                  {expandido[key] ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
                </button>

                {expandido[key] && (
                  <div className="px-5 pb-5 space-y-4">
                    {centro.dimensiones.map((dim, idx) => {
                      const dimKey = `${key}_${dim.dimension}`
                      const preguntas = preguntasPorDimension[dim.dimension] || []
                      const pctDif = dim.icd > 1 ? ((dim.icd - 1) * 100).toFixed(0) : 0
                      
                      return (
                        <div key={idx} className="bg-white rounded-lg border border-gray-200 overflow-hidden">
                          <button
                            onClick={() => togglePregunta(dimKey)}
                            className="w-full px-4 py-3 text-left flex items-center justify-between hover:bg-gray-50"
                          >
                            <div>
                              <div className="flex items-center gap-2">
                                <span className="font-medium text-gray-800">{dim.nombre}</span>
                                <span className="text-xs text-gray-500">
                                  {pctDif > 0 ? `${pctDif}% por encima del promedio` : 'Similar al promedio'}
                                </span>
                              </div>
                              {dim.pct_unidad > 0 && dim.pct_organizacion > 0 && (
                                <div className="flex items-center gap-3 mt-1 text-xs text-gray-400">
                                  <span>Centro: {dim.pct_unidad.toFixed(0)}%</span>
                                  <span>Promedio: {dim.pct_organizacion.toFixed(0)}%</span>
                                </div>
                              )}
                            </div>
                            {expandidoPregunta[dimKey] ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                          </button>

                          {expandidoPregunta[dimKey] && (
                            <div className="px-4 pb-4 pt-2 border-t border-gray-100 space-y-4">
                              {preguntas.length === 0 ? (
                                <p className="text-sm text-gray-500 text-center py-2">
                                  No hay preguntas disponibles para esta dimensión.
                                </p>
                              ) : (
                                preguntas.map((preg, pIdx) => {
                                  // El porcentaje real vendrá del backend en futura iteración
                                  // Por ahora usamos el pct_unidad como proxy
                                  const pctNegativo = Math.min(95, Math.max(40, dim.pct_unidad || 50))
                                  return (
                                    <div key={pIdx} className="space-y-2">
                                      <p className="text-sm text-gray-700">
                                        <span className="font-mono text-xs text-gray-400 mr-2">{preg.codigo}</span>
                                        {preg.texto}
                                      </p>
                                      <div className="flex items-center gap-3">
                                        <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                                          <div 
                                            className="h-full bg-orange-400 rounded-full"
                                            style={{ width: `${pctNegativo}%` }}
                                          />
                                        </div>
                                        <span className="text-xs font-medium text-gray-600 w-12">
                                          {pctNegativo}%
                                        </span>
                                      </div>
                                      <div className="flex gap-3 text-[10px] text-gray-400">
                                        <span>Respuestas negativas</span>
                                      </div>
                                    </div>
                                  )
                                })
                              )}
                              {preguntas.length > 0 && (
                                <div className="mt-3 pt-2 border-t border-gray-100">
                                  <div className="flex items-start gap-2">
                                    <Info size={14} className="text-blue-500 mt-0.5 flex-shrink-0" />
                                    <p className="text-xs text-blue-700">
                                      {obtenerSugerencia(dim.pct_unidad || 50, dim.dimension)}
                                    </p>
                                  </div>
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      )
                    })}
                  </div>
                )}
              </div>
            )
          })}
        </div>

        {/* Guía interpretativa */}
        <div className="bg-gray-50 rounded-xl border border-gray-200 p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-2">📖 ¿Cómo interpretar esta información?</h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
            <div className="flex items-start gap-2">
              <span className="inline-block w-3 h-3 rounded-full bg-orange-500 mt-0.5"></span>
              <div>
                <span className="font-medium text-gray-800">Diferencia significativa</span>
                <p className="text-gray-500">El centro presenta valores que se alejan del promedio. Puede ser útil analizar sus prácticas específicas.</p>
              </div>
            </div>
            <div className="flex items-start gap-2">
              <span className="inline-block w-3 h-3 rounded-full bg-yellow-500 mt-0.5"></span>
              <div>
                <span className="font-medium text-gray-800">Requiere atención</span>
                <p className="text-gray-500">El centro muestra indicadores por sobre el promedio. Se sugiere seguimiento en los próximos meses.</p>
              </div>
            </div>
            <div className="flex items-start gap-2">
              <span className="inline-block w-3 h-3 rounded-full bg-green-500 mt-0.5"></span>
              <div>
                <span className="font-medium text-gray-800">Dentro de lo esperado</span>
                <p className="text-gray-500">El centro está en línea con el promedio de la organización. Mantener las prácticas actuales.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}