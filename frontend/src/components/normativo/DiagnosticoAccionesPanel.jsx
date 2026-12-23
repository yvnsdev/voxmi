import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { EmptyState } from '@/components/shared/EmptyState'
import { EstadoMedidaBadge } from '@/components/shared/EstadoBadge'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { AlertTriangle, CheckCircle2, ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'

export function DiagnosticoAccionesPanel({ orgId: orgIdProp, modoOAL = false }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore
  const [expandidas, setExpandidas] = useState(new Set())

  const { data, isLoading } = useQuery({
    queryKey: QK.DIAGNOSTICO_ACCIONES(orgId),
    queryFn: async () => {
      const res = await api.get(`/gestion/diagnostico-acciones/${orgId}`)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-52 mb-4" />
        {[1,2,3].map(i => <Skeleton key={i} className="h-16 w-full mb-3 rounded-lg" />)}
      </div>
    )
  }

  if (!data?.disponible) {
    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Diagnóstico y acciones</h2>
        </div>
        <EmptyState
          titulo="Sin diagnóstico CEAL-SM disponible"
          descripcion={data?.mensaje || 'Aplique el cuestionario CEAL-SM para ver las áreas de intervención.'}
        />
      </div>
    )
  }

  const conexiones = data.conexiones || []
  const toggle = (codigo) => {
    setExpandidas(prev => {
      const next = new Set(prev)
      next.has(codigo) ? next.delete(codigo) : next.add(codigo)
      return next
    })
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900">Diagnóstico y acciones</h2>
          <div className="flex items-center gap-3 text-xs text-gray-500">
            <span className="flex items-center gap-1">
              <CheckCircle2 size={12} className="text-green-500" />
              {data.dimensiones_con_medida} con medidas
            </span>
            {data.dimensiones_sin_medida > 0 && (
              <span className="flex items-center gap-1 text-amber-600">
                <AlertTriangle size={12} />
                {data.dimensiones_sin_medida} sin medidas
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="p-5 space-y-3">
        {conexiones.map((conexion) => {
          const expandida = expandidas.has(conexion.dimension_codigo)
          const sinMedidas = conexion.sin_medidas

          return (
            <div
              key={conexion.dimension_codigo}
              className={cn(
                'rounded-lg border',
                conexion.es_critica
                  ? 'border-red-200 bg-red-50'
                  : 'border-gray-200 bg-gray-50'
              )}
            >
              <button
                onClick={() => toggle(conexion.dimension_codigo)}
                className="w-full flex items-center justify-between px-4 py-3 text-left"
              >
                <div className="flex items-center gap-3">
                  <div className={cn(
                    'text-xs px-2 py-0.5 rounded-full font-medium',
                    conexion.pct_riesgo_alto >= 50
                      ? 'bg-red-100 text-red-700'
                      : 'bg-amber-100 text-amber-700'
                  )}>
                    {conexion.pct_riesgo_alto.toFixed(0)}% riesgo alto
                  </div>
                  <span className="text-sm font-medium text-gray-900">
                    {conexion.dimension_nombre}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  {sinMedidas ? (
                    <span className="text-xs text-amber-600 font-medium">Sin medidas</span>
                  ) : (
                    <span className="text-xs text-gray-500">
                      {conexion.medidas.length} medida{conexion.medidas.length !== 1 ? 's' : ''}
                    </span>
                  )}
                  {expandida
                    ? <ChevronUp size={14} className="text-gray-400" />
                    : <ChevronDown size={14} className="text-gray-400" />
                  }
                </div>
              </button>

              {expandida && (
                <div className="px-4 pb-3 border-t border-gray-200">
                  {sinMedidas ? (
                    <div className="py-3">
                      <p className="text-xs text-amber-700">
                        {conexion.mensaje_sin_medidas}
                      </p>
                    </div>
                  ) : (
                    <div className="space-y-2 pt-3">
                      {conexion.medidas.map((medida) => (
                        <div
                          key={medida.id}
                          className="flex items-center justify-between gap-3 bg-white rounded-lg px-3 py-2.5 border border-gray-200"
                        >
                          <p className="text-xs text-gray-700 flex-1">{medida.descripcion}</p>
                          <div className="flex items-center gap-2 flex-shrink-0">
                            <EstadoMedidaBadge estadoCodigo={medida.estado} />
                            {medida.dias_restantes !== null && (
                              <span className={cn(
                                'text-xs',
                                medida.dias_restantes < 0 ? 'text-red-600' :
                                medida.dias_restantes <= 15 ? 'text-amber-600' :
                                'text-gray-400'
                              )}>
                                {medida.dias_restantes < 0
                                  ? `${Math.abs(medida.dias_restantes)}d vencida`
                                  : `${medida.dias_restantes}d`
                                }
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}