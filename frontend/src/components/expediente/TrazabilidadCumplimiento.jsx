import { useTrazabilidad } from '@/hooks/useMonitoreo'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { Shield, TrendingDown, TrendingUp, AlertTriangle, CheckCircle2 } from 'lucide-react'

/**
 * Sección 5 — Trazabilidad del cumplimiento.
 * 
 * Muestra para cada dimensión CEAL:
 * Diagnóstico → Medida → Verificación → Impacto
 */
export function TrazabilidadCumplimiento() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const { data, isLoading } = useTrazabilidad(orgId)

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-48 mb-4" />
        {[1,2,3,4].map(i => <Skeleton key={i} className="h-12 w-full mb-2 rounded-lg" />)}
      </div>
    )
  }

  if (!data?.disponible) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <p className="text-sm text-gray-500 text-center py-8">
          {data?.mensaje || 'No hay datos de trazabilidad disponibles.'}
        </p>
      </div>
    )
  }

  const resumen = data.resumen || {}

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
              <Shield size={15} className="text-voxmi-600" />
              Trazabilidad del cumplimiento
            </h2>
            <p className="text-xs text-gray-400 mt-0.5">
              Diagnóstico → Medida → Verificación → Impacto
            </p>
          </div>
          <div className="flex items-center gap-3 text-xs text-gray-500">
            <span>{resumen.con_medida || 0} con medida</span>
            <span>{resumen.con_evidencia || 0} con evidencia</span>
            <span>{resumen.con_impacto_positivo || 0} con mejora</span>
          </div>
        </div>
      </div>

      <div className="divide-y divide-gray-100">
        {(data.trazabilidad || []).map((item) => (
          <div key={item.dimension_codigo} className="px-5 py-4">
            <div className="flex items-start justify-between gap-4">
              {/* Dimensión */}
              <div className="flex-1">
                <p className="text-sm font-medium text-gray-900">{item.dimension_nombre}</p>
                
                {/* Trazabilidad */}
                <div className="flex items-center gap-2 mt-2 flex-wrap">
                  {/* Diagnóstico */}
                  <span className="text-xs text-gray-500">
                    CEAL: {item.diagnostico?.valor || '—'}
                  </span>
                  <span className="text-gray-300">→</span>

                  {/* Medida */}
                  {item.medida ? (
                    <>
                      <span className="text-xs text-gray-700">{item.medida.descripcion}</span>
                      <span className={cn(
                        'text-xs px-1.5 py-0.5 rounded-full font-medium',
                        item.medida.estado === 'verificada' ? 'bg-green-100 text-green-700' :
                        item.medida.estado === 'ejecucion' ? 'bg-amber-100 text-amber-700' :
                        'bg-gray-100 text-gray-600'
                      )}>
                        {item.medida.estado}
                      </span>
                      {item.medida.tiene_evidencia && (
                        <span className="text-xs text-voxmi-600">📎</span>
                      )}
                    </>
                  ) : (
                    <span className="text-xs text-red-500 flex items-center gap-1">
                      <AlertTriangle size={10} /> Sin medida
                    </span>
                  )}
                  <span className="text-gray-300">→</span>

                  {/* Impacto */}
                  {item.impacto ? (
                    item.impacto.mejora ? (
                      <span className="text-xs text-green-600 flex items-center gap-1">
                        <TrendingDown size={10} /> Mejoró {Math.abs(item.impacto.diferencia)} pts
                      </span>
                    ) : (
                      <span className="text-xs text-gray-500">Sin cambio</span>
                    )
                  ) : (
                    <span className="text-xs text-gray-400">Sin medición</span>
                  )}
                </div>
              </div>

              {/* Icono de estado */}
              <div className="flex-shrink-0">
                {item.medida?.estado === 'verificada' && item.impacto?.mejora ? (
                  <CheckCircle2 size={16} className="text-green-500" />
                ) : item.medida ? (
                  <TrendingUp size={16} className="text-amber-500" />
                ) : (
                  <AlertTriangle size={16} className="text-red-400" />
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Nota */}
      <div className="px-5 py-3 border-t border-gray-100">
        <p className="text-xs text-gray-400">
          Esta trazabilidad permite demostrar el cumplimiento del ciclo de vigilancia ante fiscalizaciones.
        </p>
      </div>
    </div>
  )
}