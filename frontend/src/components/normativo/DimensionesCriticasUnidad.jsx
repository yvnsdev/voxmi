import { cn } from '@/lib/utils'
import { AlertTriangle } from 'lucide-react'

/**
 * Sección 2 — Dimensiones críticas de una unidad seleccionada.
 * 
 * Muestra las 6 dimensiones con mayor % de riesgo alto,
 * jerarquizadas visualmente.
 * Usa datos reales del endpoint /diagnostico/unidades
 */
export function DimensionesCriticasUnidad({ unidad }) {
  if (!unidad) return null

  // Mapeo de códigos CEAL a nombres legibles
  const nombresDimensiones = {
    'CT': 'Carga de trabajo',
    'EM': 'Exigencias emocionales',
    'DP': 'Desarrollo profesional',
    'RC': 'Reconocimiento',
    'CR': 'Conflicto de rol',
    'QL': 'Liderazgo',
    'CM': 'Compañerismo',
    'IT': 'Confianza institucional',
    'TV': 'Trabajo-vida personal',
    'CJ': 'Confianza y justicia',
    'VU': 'Vulnerabilidad',
    'VA': 'Violencia y acoso'
  }

  // Tomar dimensiones reales del endpoint
  const dimensionesReales = unidad.dimensiones || []
  
  // Convertir a formato de visualización y ordenar por % riesgo alto
  const dimensiones = dimensionesReales
    .map(d => ({
      nombre: nombresDimensiones[d.codigo] || d.codigo,
      pct: d.pct_riesgo_alto,
      codigo: d.codigo,
      critica: d.pct_riesgo_alto >= 50
    }))
    .sort((a, b) => b.pct - a.pct)
    .slice(0, 6) // Tomar las 6 más críticas

  const getJerarquia = (pct) => {
    if (pct >= 50) return 'critica'
    if (pct >= 20) return 'media'
    return 'baja'
  }

  const configJerarquia = {
    critica: { barra: 'h-3', color: 'bg-red-500', texto: 'text-red-700 font-semibold', icono: true },
    media: { barra: 'h-2.5', color: 'bg-amber-400', texto: 'text-amber-700 font-medium', icono: false },
    baja: { barra: 'h-2', color: 'bg-gray-300', texto: 'text-gray-500', icono: false },
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <h2 className="text-sm font-semibold text-gray-900">
          Dimensiones críticas — {unidad.nombre}
        </h2>
        <p className="text-xs text-gray-400 mt-0.5">
          {unidad.dotacion} trabajadores · Estado: {unidad.estado}
        </p>
      </div>

      <div className="p-5 space-y-3">
        {dimensiones.map((dim) => {
          const jerarquia = getJerarquia(dim.pct)
          const config = configJerarquia[jerarquia]

          return (
            <div key={dim.codigo}>
              <div className="flex items-center justify-between mb-1">
                <span className={cn('text-xs', config.texto)}>
                  {dim.nombre}
                  {config.icono && (
                    <span className="ml-1.5 text-red-500">
                      <AlertTriangle size={10} className="inline" />
                    </span>
                  )}
                </span>
                <span className={cn(
                  'text-xs',
                  jerarquia === 'critica' ? 'text-red-600 font-medium' :
                  jerarquia === 'media' ? 'text-amber-600' : 'text-gray-400'
                )}>
                  {Math.round(dim.pct)}% alto
                </span>
              </div>
              <div className={cn('flex rounded-full overflow-hidden bg-gray-100', config.barra)}>
                <div className="bg-green-400" style={{ width: `${100 - dim.pct}%` }} />
                <div className={config.color} style={{ width: `${dim.pct}%` }} />
              </div>
            </div>
          )
        })}

        <p className="text-xs text-gray-400 pt-2 border-t border-gray-100">
          Mostrando las 6 dimensiones con mayor porcentaje de riesgo alto
        </p>
      </div>
    </div>
  )
}