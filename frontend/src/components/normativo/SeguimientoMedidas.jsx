import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { EstadoMedidaBadge } from '@/components/shared/EstadoBadge'
import { EmptyState } from '@/components/shared/EmptyState'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { cn } from '@/lib/utils'
import { textoPlazo, colorPlazo } from '@/lib/utils'
import { Paperclip, CheckSquare, TrendingDown, TrendingUp, Minus } from 'lucide-react'
import { useState } from 'react'
import { ActualizarMedidaModal } from './ActualizarMedidaModal'

export function SeguimientoMedidas({ orgId: orgIdProp, modoOAL = false }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore
  const [medidaSeleccionada, setMedidaSeleccionada] = useState(null)
  const [medidaImpacto, setMedidaImpacto] = useState(null)

  const { data: medidas = [], isLoading } = useQuery({
    queryKey: QK.MEDIDAS(orgId),
    queryFn: async () => {
      const res = await api.get('/gestion/medidas', { params: { organizacion_id: orgId } })
      return res.data.data || []
    },
    enabled: !!orgId,
    staleTime: 3 * 60 * 1000,
  })

  // Obtener impacto de una medida
  const fetchImpacto = async (medidaId) => {
    try {
      const res = await api.get(`/gestion/medidas/${medidaId}/impacto`)
      return res.data.data
    } catch {
      return null
    }
  }

  const handleVerImpacto = async (medida) => {
    if (medidaImpacto?.medida_id === medida.id) {
      setMedidaImpacto(null)
      return
    }
    const impacto = await fetchImpacto(medida.id)
    setMedidaImpacto(impacto)
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-44 mb-4" />
        {[1,2,3].map(i => <Skeleton key={i} className="h-12 w-full mb-2 rounded-lg" />)}
      </div>
    )
  }

  if (medidas.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Seguimiento de medidas</h2>
        </div>
        <EmptyState
          icono={CheckSquare}
          titulo="Sin medidas prescritas"
          descripcion="La OAL prescribirá las medidas de intervención una vez analizado el diagnóstico."
        />
      </div>
    )
  }

  const medidasVencidas = medidas.filter(m => m.estado === 'vencida').length

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900">Seguimiento de medidas</h2>
          <div className="flex items-center gap-2 text-xs">
            <span className="text-gray-500">{medidas.length} medidas</span>
            {medidasVencidas > 0 && (
              <span className="text-red-600 font-medium">
                · {medidasVencidas} vencida{medidasVencidas > 1 ? 's' : ''}
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="divide-y divide-gray-100">
        <div className="grid grid-cols-12 gap-3 px-5 py-2 text-xs font-medium text-gray-400 uppercase tracking-wide">
          <div className="col-span-3">Medida</div>
          <div className="col-span-2">Área</div>
          <div className="col-span-2">Estado</div>
          <div className="col-span-2">Plazo</div>
          <div className="col-span-2">Impacto</div>
          <div className="col-span-1"></div>
        </div>

        {medidas.map((medida) => {
          const mostrarImpacto = medidaImpacto?.medida_id === medida.id

          return (
            <div key={medida.id}>
              <div
                className={cn(
                  'grid grid-cols-12 gap-3 px-5 py-3.5 items-center',
                  medida.estado === 'vencida' && 'bg-red-50'
                )}
              >
                <div className="col-span-3">
                  <p className="text-sm text-gray-900 line-clamp-2">{medida.descripcion}</p>
                </div>
                <div className="col-span-2">
                  <span className="text-xs text-gray-500">{medida.dimension_nombre || medida.dimension}</span>
                </div>
                <div className="col-span-2">
                  <EstadoMedidaBadge estadoCodigo={medida.estado} />
                </div>
                <div className="col-span-2">
                  <span className={cn('text-xs', colorPlazo(medida.dias_restantes))}>
                    {textoPlazo(medida.dias_restantes)}
                  </span>
                </div>
                <div className="col-span-2">
                  {(medida.estado === 'verificada' || medida.estado === 'ejecucion') ? (
                    <button
                      onClick={() => handleVerImpacto(medida)}
                      className="text-xs text-voxmi-600 hover:underline"
                    >
                      {mostrarImpacto ? 'Ocultar' : 'Ver impacto'}
                    </button>
                  ) : medida.estado === 'vencida' ? (
                    <span className="text-xs text-red-400">Pendiente</span>
                  ) : (
                    <span className="text-xs text-gray-400">—</span>
                  )}
                </div>
                <div className="col-span-1 flex justify-end">
                  {!modoOAL && (
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 flex-shrink-0"
                      onClick={() => setMedidaSeleccionada(medida)}
                      title="Actualizar medida"
                    >
                      <Paperclip size={13} />
                    </Button>
                  )}
                </div>
              </div>

              {/* Panel de impacto expandible */}
              {mostrarImpacto && medidaImpacto && (
                <div className="px-5 pb-4 bg-gray-50 border-t border-gray-100">
                  {medidaImpacto.impacto !== null ? (
                    <div className="pt-3 space-y-2">
                      <div className="flex items-center gap-2">
                        {medidaImpacto.mejora ? (
                          <TrendingDown size={14} className="text-green-500" />
                        ) : (
                          <TrendingUp size={14} className="text-red-500" />
                        )}
                        <span className={cn(
                          'text-xs font-medium',
                          medidaImpacto.mejora ? 'text-green-700' : 'text-red-700'
                        )}>
                          {medidaImpacto.mejora ? 'Mejoró' : 'Sin mejora detectada'}
                          {medidaImpacto.impacto_porcentaje !== null && 
                            ` · ${Math.abs(medidaImpacto.impacto_porcentaje)}%`}
                        </span>
                      </div>

                      {/* Barras Antes/Después */}
                      <div className="space-y-1">
                        <div className="flex items-center justify-between">
                          <span className="text-xs text-gray-500">Antes (CEAL-SM)</span>
                          <span className="text-xs text-gray-700">{medidaImpacto.antes.valor}</span>
                        </div>
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-red-400 rounded-full"
                            style={{ width: `${((medidaImpacto.antes.valor || 0) / 4) * 100}%` }}
                          />
                        </div>
                      </div>
                      <div className="space-y-1">
                        <div className="flex items-center justify-between">
                          <span className="text-xs text-gray-500">Ahora (Encuesta de seguimiento)</span>
                          <span className="text-xs text-gray-700">{medidaImpacto.despues.valor}</span>
                        </div>
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div
                            className={cn(
                              'h-full rounded-full',
                              medidaImpacto.mejora ? 'bg-green-400' : 'bg-red-400'
                            )}
                            style={{ width: `${((medidaImpacto.despues.valor || 0) / 4) * 100}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="pt-3">
                      <div className="flex items-center gap-2">
                        <Minus size={14} className="text-gray-400" />
                        <span className="text-xs text-gray-500">
                          Impacto visible en la próxima encuesta de seguimiento
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>

      {medidaSeleccionada && (
        <ActualizarMedidaModal
          medida={medidaSeleccionada}
          onClose={() => setMedidaSeleccionada(null)}
        />
      )}
    </div>
  )
}