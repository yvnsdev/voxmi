import { useCicloVigilancia } from '@/hooks/useCicloVigilancia'
import { useAuthStore } from '@/lib/store'
import { cn } from '@/lib/utils'
import { formatFechaCorta } from '@/lib/utils'
import { Check, AlertCircle, Clock, Circle, ChevronDown, ChevronUp } from 'lucide-react'
import { EmptyState } from '@/components/shared/EmptyState'
import { Skeleton } from '@/components/ui/skeleton'
import { useState } from 'react'

// Mapeo de nombres de etapas (solo para visualización)
const NOMBRES_ETAPAS = {
  1: 'Constitución del Comité de Aplicación',
  2: 'Planificación de la aplicación',
  3: 'Aplicación del cuestionario CEAL-SM',
  4: 'Análisis participativo',
  5: 'Prescripción de medidas',
  6: 'Implementación y seguimiento de medidas',
  7: 'Verificación y evaluación del ciclo',
}

const NORMATIVA_ETAPAS = {
  1: 'Protocolo MINSAL 2022',
  2: 'Manual SUSESO',
  3: 'Manual SUSESO / SUSESO 2023',
  4: 'Protocolo MINSAL 2022',
  5: 'Protocolo MINSAL 2022',
  6: 'Protocolo MINSAL 2022',
  7: 'Protocolo MINSAL 2022',
}

const ESTADO_CONFIG = {
  completada: { icono: Check, color: 'bg-green-500', texto: 'Completada' },
  en_curso: { icono: Clock, color: 'bg-blue-500', texto: 'En curso' },
  pendiente: { icono: Circle, color: 'bg-gray-300', texto: 'Pendiente' },
}

export function CicloVigilanciaTimeline({ orgId: orgIdProp, modoOAL = false }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore
  const [expandidas, setExpandidas] = useState(new Set())

  const { data, isLoading } = useCicloVigilancia(orgId)

  const toggleEtapa = (numero) => {
    setExpandidas(prev => {
      const next = new Set(prev)
      if (next.has(numero)) next.delete(numero)
      else next.add(numero)
      return next
    })
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-48 mb-4" />
        {[1, 2, 3, 4].map(i => (
          <div key={i} className="flex gap-3 mb-4">
            <Skeleton className="w-7 h-7 rounded-full flex-shrink-0" />
            <div className="flex-1">
              <Skeleton className="h-4 w-32 mb-1" />
              <Skeleton className="h-3 w-full" />
            </div>
          </div>
        ))}
      </div>
    )
  }

  if (!data?.disponible) {
    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Proceso de vigilancia normativo</h2>
        </div>
        <EmptyState
          icono={AlertCircle}
          titulo="Ciclo de vigilancia no iniciado"
          descripcion="No hay un ciclo de vigilancia activo para esta organización."
        />
      </div>
    )
  }

  const etapas = data.etapas || []
  const porcentajeAvance = data.porcentaje_avance || 0
  const cicloActivo = data.ciclo_activo

  if (etapas.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5 text-center">
        <p className="text-sm text-gray-500">No hay etapas disponibles</p>
      </div>
    )
  }

  // Ordenar etapas por número
  const etapasOrdenadas = [...etapas].sort((a, b) => a.numero - b.numero)

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-gray-900">Proceso de vigilancia normativo</h2>
            {cicloActivo && (
              <p className="text-xs text-gray-400 mt-0.5">
                Ciclo N°{cicloActivo.numero} · Iniciado el {formatFechaCorta(cicloActivo.fecha_inicio)}
              </p>
            )}
          </div>
          <span className="text-xs font-medium text-gray-600">
            {porcentajeAvance}% completado
          </span>
        </div>
        <div className="mt-2 h-1.5 bg-gray-100 rounded-full overflow-hidden">
          <div
            className="h-full bg-voxmi-600 rounded-full transition-all duration-500"
            style={{ width: `${porcentajeAvance}%` }}
          />
        </div>
      </div>

      <div className="divide-y divide-gray-100">
        {etapasOrdenadas.map((etapa, idx) => {
          const config = ESTADO_CONFIG[etapa.estado] || ESTADO_CONFIG.pendiente
          const Icono = config.icono
          const nombre = NOMBRES_ETAPAS[etapa.numero] || etapa.nombre
          const normativa = NORMATIVA_ETAPAS[etapa.numero] || etapa.normativa
          const expandida = expandidas.has(etapa.numero)

          return (
            <div key={etapa.numero} className="bg-white">
              <button
                onClick={() => toggleEtapa(etapa.numero)}
                className="w-full flex items-center gap-4 px-5 py-4 text-left hover:bg-gray-50 transition-colors"
              >
                <div className={cn(
                  'w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0',
                  config.color
                )}>
                  <Icono size={14} className="text-white" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <p className="text-sm font-medium text-gray-900">
                      {nombre}
                    </p>
                    <span className={cn(
                      'text-[10px] px-2 py-0.5 rounded-full',
                      etapa.estado === 'completada' ? 'bg-green-100 text-green-700' :
                      etapa.estado === 'en_curso' ? 'bg-blue-100 text-blue-700' :
                      'bg-gray-100 text-gray-500'
                    )}>
                      {config.texto}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {etapa.descripcion}
                  </p>
                  {expandida && (
                    <div className="mt-3 pt-3 border-t border-gray-100">
                      <div className="flex items-center justify-between">
                        <p className="text-xs text-gray-400">
                          Normativa: {normativa}
                        </p>
                        {etapa.fecha_cumplimiento && (
                          <p className="text-xs text-gray-400">
                            Completada: {formatFechaCorta(etapa.fecha_cumplimiento)}
                          </p>
                        )}
                      </div>
                      {etapa.accion_disponible && !modoOAL && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            console.log('Acción:', etapa.accion_disponible)
                          }}
                          className="mt-2 text-xs text-voxmi-600 hover:text-voxmi-800 font-medium"
                        >
                          → {etapa.accion_disponible}
                        </button>
                      )}
                    </div>
                  )}
                </div>
                <div className="flex-shrink-0">
                  {expandida ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
                </div>
              </button>
            </div>
          )
        })}
      </div>
    </div>
  )
}