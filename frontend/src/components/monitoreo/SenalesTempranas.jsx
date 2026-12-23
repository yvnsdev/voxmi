import { useState } from 'react'
import { ChevronDown, ChevronUp, TrendingUp, TrendingDown, Minus } from 'lucide-react'
import { cn } from '@/lib/utils'

/* ==========================================================================
   SEÑALES TEMPRANAS — Factores latentes F1-F6
   Detecta deterioro antes que el IEP lo refleje.
   Expandible por defecto: colapsado.
   
   Sprint 18 - Actualización:
   - Recibe diagnóstico real del backend
   - Calcula señales activas según dimensiones reales
   ========================================================================== */

const SEÑALES_BASE = [
  {
    id: 'F1', nombre: 'Bienestar relacional',
    descripcion: 'Reconocimiento, confianza, calidad del liderazgo y vulnerabilidad',
    dimensiones: ['RC', 'CJ', 'QL', 'VU'],
    umbral: 50,
    mensajeBase: 'Sin señales de deterioro en el clima relacional.',
    mensajeActiva: 'Deterioro en el clima relacional. Revisar reconocimiento, confianza y liderazgo.'
  },
  {
    id: 'F2', nombre: 'Exigencias',
    descripcion: 'Carga de trabajo, exigencias emocionales y equilibrio trabajo-vida',
    dimensiones: ['CT', 'EM', 'TV'],
    umbral: 50,
    mensajeBase: 'Las exigencias se mantienen dentro de lo esperado.',
    mensajeActiva: 'Aumento en las exigencias. Revisar carga de trabajo y equilibrio vida-trabajo.'
  },
  {
    id: 'F3', nombre: 'Compañerismo',
    descripcion: 'Apoyo entre pares y sentido de equipo',
    dimensiones: ['CM', 'IT'],
    umbral: 30,
    mensajeBase: 'El tejido de apoyo entre compañeros se mantiene estable.',
    mensajeActiva: 'Deterioro en el compañerismo. Fortalecer trabajo en equipo.'
  },
  {
    id: 'F4', nombre: 'Desarrollo profesional',
    descripcion: 'Oportunidades de crecimiento y aprendizaje',
    dimensiones: ['DP'],
    umbral: 30,
    mensajeBase: 'Sin señales de estancamiento en el desarrollo.',
    mensajeActiva: 'Estancamiento en desarrollo profesional. Revisar oportunidades de crecimiento.'
  },
  {
    id: 'F5', nombre: 'Conflicto de rol',
    descripcion: 'Ambigüedad y contradicciones en las responsabilidades',
    dimensiones: ['CR', 'RC', 'CJ'],
    umbral: 50,
    mensajeBase: 'Sin señales de conflicto de rol.',
    mensajeActiva: 'Deterioro en claridad de roles. Revisar ambigüedad y contradicciones.'
  },
  {
    id: 'F6', nombre: 'Violencia y acoso',
    descripcion: 'Conductas intimidatorias y ofensivas',
    dimensiones: ['VA'],
    umbral: 15,
    mensajeBase: 'Sin señales en esta dimensión.',
    mensajeActiva: 'Posibles señales de violencia o acoso. Requiere atención prioritaria.'
  },
]

export function SenalesTempranas({ diagnostico }) {
  const [expandida, setExpandida] = useState(false)
  
  // Extraer dimensiones del diagnóstico real del backend
  // El diagnóstico tiene unidades, cada unidad tiene dimensiones
  const dimensionesReales = diagnostico?.unidades?.[0]?.dimensiones || []
  
  // Calcular señales basadas en dimensiones reales
  const senales = SEÑALES_BASE.map(señal => {
    if (!dimensionesReales || dimensionesReales.length === 0) {
      return { ...señal, activa: false, tendencia: 'estable', mensaje: señal.mensajeBase, maxPorcentaje: 0 }
    }
    
    let activa = false
    let maxPorcentaje = 0
    
    for (const dimCode of señal.dimensiones) {
      const dimData = dimensionesReales.find(d => d.codigo === dimCode)
      if (dimData) {
        const pctAlto = dimData.pct_riesgo_alto || 0
        if (pctAlto > maxPorcentaje) maxPorcentaje = pctAlto
        if (pctAlto >= señal.umbral) {
          activa = true
        }
      }
    }
    
    const tendencia = activa ? 'subiendo' : 'estable'
    const mensaje = activa 
      ? `${señal.mensajeActiva} (${Math.round(maxPorcentaje)}% de trabajadores en riesgo alto)`
      : señal.mensajeBase
    
    return {
      ...señal,
      activa,
      tendencia,
      mensaje,
      maxPorcentaje: Math.round(maxPorcentaje)
    }
  })
  
  const activas = senales.filter(s => s.activa)

  const iconoTendencia = (tendencia) => {
    if (tendencia === 'subiendo') return <TrendingUp size={14} className="text-red-500" />
    if (tendencia === 'bajando') return <TrendingDown size={14} className="text-green-500" />
    return <Minus size={14} className="text-gray-400" />
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <button
        onClick={() => setExpandida(!expandida)}
        className="w-full flex items-center justify-between px-5 py-4 text-left"
      >
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-semibold text-gray-900">Señales tempranas</h2>
          {activas.length > 0 && (
            <span className="text-xs px-2 py-0.5 bg-amber-100 text-amber-700 rounded-full border border-amber-200">
              {activas.length} activa{activas.length > 1 ? 's' : ''}
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {!expandida && activas.length > 0 && (
            <span className="text-xs text-amber-600 hidden sm:inline">
              {activas.map(s => s.nombre).join(', ')}
            </span>
          )}
          {expandida ? <ChevronUp size={16} className="text-gray-400" />
            : <ChevronDown size={16} className="text-gray-400" />}
        </div>
      </button>

      {expandida && (
        <div className="px-5 pb-4 space-y-3">
          <p className="text-xs text-gray-400">
            El modelo detecta señales bajo la superficie antes de que la encuesta las refleje.
            No son alertas: son sugerencias para conversar con el comité.
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {senales.map(señal => (
              <div key={señal.id}
                className={cn('p-3 rounded-lg border',
                  señal.activa ? 'bg-amber-50 border-amber-200' : 'bg-gray-50 border-gray-200')}>
                <div className="flex items-center justify-between mb-1">
                  <p className={cn('text-xs font-medium',
                    señal.activa ? 'text-amber-800' : 'text-gray-600')}>
                    {señal.nombre}
                  </p>
                  {iconoTendencia(señal.tendencia)}
                </div>
                <p className="text-[11px] text-gray-500 mb-1">{señal.descripcion}</p>
                <p className="text-[10px] text-gray-400 mb-2">Dimensiones: {señal.dimensiones.join(', ')}</p>
                <p className={cn('text-[11px] leading-relaxed',
                  señal.activa ? 'text-amber-700' : 'text-gray-500')}>
                  {señal.mensaje}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}