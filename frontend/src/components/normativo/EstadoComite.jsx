import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { EmptyState } from '@/components/shared/EmptyState'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { formatFechaCorta, formatDistancia } from '@/lib/utils'
import { Users, FileText, Plus } from 'lucide-react'
import { useState } from 'react'
import { RegistrarActaModal } from './RegistrarActaModal'

export function EstadoComite({ orgId: orgIdProp, modoOAL = false }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore
  const [modalActa, setModalActa] = useState(false)

  const { data, isLoading } = useQuery({
    queryKey: QK.COMITE_ESTADO(orgId),
    queryFn: async () => {
      const res = await api.get('/gestion/comite', { params: { organizacion_id: orgId } })
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 10 * 60 * 1000,
  })

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-44 mb-4" />
        <Skeleton className="h-16 w-full rounded-lg" />
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900">Comité de Aplicación</h2>
          {!modoOAL && data?.existe && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setModalActa(true)}
              className="text-xs h-7"
            >
              <Plus size={12} className="mr-1" />
              Registrar acta
            </Button>
          )}
        </div>
      </div>

      <div className="p-5">
        {!data?.existe ? (
          <EmptyState
            icono={Users}
            titulo="Comité no constituido"
            descripcion="El Comité de Aplicación debe constituirse antes de iniciar el proceso de vigilancia."
            accion={!modoOAL ? 'Registrar constitución del comité' : null}
            onAccion={() => {}}
          />
        ) : (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-xs text-gray-500">Estado</p>
                <p className="text-sm font-medium text-gray-900 mt-0.5 capitalize">
                  {data.estado}
                </p>
              </div>
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-xs text-gray-500">Constituido</p>
                <p className="text-sm font-medium text-gray-900 mt-0.5">
                  {formatFechaCorta(data.fecha_constitucion)}
                </p>
              </div>
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-xs text-gray-500">Miembros</p>
                <p className="text-sm font-medium text-gray-900 mt-0.5">
                  {data.miembros?.length || 0} integrantes
                </p>
              </div>
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-xs text-gray-500">Última acta</p>
                <p className="text-sm font-medium text-gray-900 mt-0.5">
                  {data.actas?.length > 0
                    ? formatDistancia(data.actas[0].fecha_reunion)
                    : 'Sin actas'}
                </p>
              </div>
            </div>

            {data.actas?.length > 0 && (
              <div>
                <p className="text-xs font-medium text-gray-500 mb-2">Actas recientes</p>
                <div className="space-y-1.5">
                  {data.actas.slice(0, 3).map((acta) => (
                    <div
                      key={acta.id}
                      className="flex items-center gap-3 px-3 py-2 bg-gray-50 rounded-lg"
                    >
                      <FileText size={13} className="text-gray-400 flex-shrink-0" />
                      <div className="flex-1 min-w-0">
                        <p className="text-xs text-gray-700 truncate">
                          Acta N°{acta.numero_acta} — {acta.tipo}
                        </p>
                      </div>
                      <span className="text-xs text-gray-400 flex-shrink-0">
                        {formatFechaCorta(acta.fecha_reunion)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {modalActa && (
        <RegistrarActaModal orgId={orgId} onClose={() => setModalActa(false)} />
      )}
    </div>
  )
}