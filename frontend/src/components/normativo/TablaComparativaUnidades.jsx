import { useDiagnosticoUnidades } from '@/hooks/useMonitoreo'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { TrendingUp, TrendingDown, Minus, AlertTriangle } from 'lucide-react'

/**
 * Sección 2 — Tabla comparativa de unidades de análisis.
 * 
 * Muestra IEP/IGR por centro de costo con estado en lenguaje simple.
 * Al seleccionar una unidad, expande sus dimensiones críticas.
 */
export function TablaComparativaUnidades({ onSeleccionarUnidad }) {
  const orgId = useAuthStore((s) => s.getOrgId())
  const { data, isLoading } = useDiagnosticoUnidades(orgId)

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-48 mb-4" />
        {[1,2,3].map(i => (
          <div key={i} className="flex gap-4 mb-3">
            <Skeleton className="h-4 flex-1" />
            <Skeleton className="h-4 w-20" />
            <Skeleton className="h-4 w-20" />
            <Skeleton className="h-4 w-24" />
          </div>
        ))}
      </div>
    )
  }

  if (!data?.unidades?.length) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <p className="text-sm text-gray-500 text-center py-8">
          {data?.mensaje || 'No hay unidades de análisis disponibles.'}
        </p>
      </div>
    )
  }

  const iconoTendencia = (tendencia) => {
    if (tendencia === 'ASCENDENTE') return <TrendingUp size={14} className="text-red-500" />
    if (tendencia === 'DESCENDENTE') return <TrendingDown size={14} className="text-green-500" />
    return <Minus size={14} className="text-gray-400" />
  }

  const colorFila = (unidad) => {
    if (unidad.requiere_accion) {
      if (unidad.estado_codigo?.includes('R4')) return 'bg-red-50 hover:bg-red-100'
      if (unidad.estado_codigo?.includes('R3')) return 'bg-orange-50 hover:bg-orange-100'
      return 'bg-amber-50 hover:bg-amber-100'
    }
    return 'hover:bg-gray-50'
  }

  const colorEstado = (estado_codigo) => {
    if (!estado_codigo) return 'text-gray-500'
    if (estado_codigo.includes('R4')) return 'text-red-700 bg-red-50 border-red-200'
    if (estado_codigo.includes('R3')) return 'text-orange-700 bg-orange-50 border-orange-200'
    if (estado_codigo.includes('R2')) return 'text-amber-700 bg-amber-50 border-amber-200'
    if (estado_codigo.includes('R5')) return 'text-blue-700 bg-blue-50 border-blue-200'
    return 'text-green-700 bg-green-50 border-green-200'
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <h2 className="text-sm font-semibold text-gray-900">Diagnóstico por unidad de análisis</h2>
        <p className="text-xs text-gray-400 mt-0.5">
          {data.total_unidades} unidades · {data.unidades_criticas || 0} requieren atención urgente
        </p>
      </div>

      {/* Tabla */}
      <div className="divide-y divide-gray-100">
        {data.unidades.map((unidad) => (
          <button
            key={unidad.centro_id}
            onClick={() => onSeleccionarUnidad?.(unidad)}
            className={cn(
              'w-full grid grid-cols-12 gap-3 px-5 py-3.5 text-left transition-colors',
              colorFila(unidad)
            )}
          >
            {/* Nombre y dotación */}
            <div className="col-span-3">
              <p className="text-sm font-medium text-gray-900">{unidad.nombre}</p>
              <p className="text-xs text-gray-400">{unidad.dotacion} trabajadores</p>
            </div>

            {/* Estado */}
            <div className="col-span-4">
              <span className={cn(
                'text-xs px-2 py-0.5 rounded-full border font-medium',
                colorEstado(unidad.estado_codigo)
              )}>
                {unidad.estado}
              </span>
              {unidad.requiere_accion && unidad.accion && (
                <p className="text-xs text-red-600 mt-1">{unidad.accion}</p>
              )}
            </div>

            {/* Tendencia */}
            <div className="col-span-2 flex items-center gap-1">
              {iconoTendencia(unidad.tendencia)}
              <span className="text-xs text-gray-500">
                {unidad.tendencia === 'ASCENDENTE' ? 'Subiendo' :
                 unidad.tendencia === 'DESCENDENTE' ? 'Bajando' : 'Estable'}
              </span>
            </div>

            {/* Indicador de acción requerida */}
            <div className="col-span-3 flex items-center justify-end">
              {unidad.requiere_accion ? (
                <span className="flex items-center gap-1 text-xs text-red-600">
                  <AlertTriangle size={12} />
                  Requiere acción
                </span>
              ) : (
                <span className="text-xs text-gray-400">En equilibrio</span>
              )}
            </div>
          </button>
        ))}
      </div>
    </div>
  )
}