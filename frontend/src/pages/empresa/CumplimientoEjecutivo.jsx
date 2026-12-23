import { useQuery } from '@tanstack/react-query'
import { cumplimientoAPI } from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import { EstadoCumplimientoBadge } from '@/components/shared/EstadoBadge'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { ESTADOS_CUMPLIMIENTO } from '@/constants/lenguaje'
import { useNavigate } from 'react-router-dom'
import { RUTAS } from '@/constants/rutas'
import { cn } from '@/lib/utils'
import { formatFechaCorta } from '@/lib/utils'
import { AlertCircle, Clock, FileText } from 'lucide-react'

export default function CumplimientoEjecutivo() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const navigate = useNavigate()

  const { data, isLoading } = useQuery({
    queryKey: QK.CUMPLIMIENTO(orgId),
    queryFn: async () => {
      const res = await cumplimientoAPI.resumen(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })

  if (isLoading) {
    return (
      <div className="flex flex-col h-full">
        <TopBar titulo="Estado de cumplimiento" />
        <div className="p-6 space-y-4">
          <Skeleton className="h-32 w-full rounded-xl" />
          <Skeleton className="h-48 w-full rounded-xl" />
        </div>
      </div>
    )
  }

  const estadoConfig = ESTADOS_CUMPLIMIENTO[data?.estado_general || 'PARCIAL']

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Estado de cumplimiento"
        subtitulo="Resumen de las obligaciones de vigilancia normativa"
        acciones={
          <Button
            variant="outline"
            size="sm"
            onClick={() => navigate(RUTAS.EMPRESA_EXPEDIENTE)}
          >
            <FileText size={14} className="mr-1.5" />
            Ver registro completo
          </Button>
        }
      />

      <div className="flex-1 overflow-auto p-6 space-y-6">

        <div className={cn(
          'rounded-xl border-2 p-6',
          estadoConfig.bgClass
        )}>
          <div className="flex items-start justify-between gap-4">
            <div>
              <EstadoCumplimientoBadge
                estadoCodigo={data?.estado_general}
                size="lg"
              />
              <p className={cn('text-sm mt-2', estadoConfig.colorClass)}>
                {data?.etiqueta}
              </p>
            </div>
            <div className="text-right">
              <p className={cn('text-3xl font-bold', estadoConfig.colorClass)}>
                {data?.porcentaje_cumplimiento}%
              </p>
              <p className="text-xs text-gray-500 mt-0.5">
                {data?.hitos_cumplidos} de {data?.hitos_total} hitos cumplidos
              </p>
            </div>
          </div>
          <div className="mt-4">
            <Progress value={data?.porcentaje_cumplimiento || 0} className="h-2" />
          </div>
        </div>

        {data?.alertas_legales?.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200">
            <div className="px-5 py-4 border-b border-gray-100">
              <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
                <AlertCircle size={15} className="text-red-500" />
                Situaciones que requieren atención
              </h2>
            </div>
            <div className="divide-y divide-gray-100">
              {data.alertas_legales.map((alerta, i) => (
                <div key={i} className="px-5 py-4">
                  <p className="text-sm font-medium text-red-700">{alerta.descripcion}</p>
                  <p className="text-xs text-gray-500 mt-1">{alerta.consecuencia}</p>
                  <p className="text-xs text-gray-400 mt-1">
                    Referencia: {alerta.normativa_referencia}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {data?.proximos_vencimientos?.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200">
            <div className="px-5 py-4 border-b border-gray-100">
              <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
                <Clock size={15} className="text-amber-500" />
                Próximos vencimientos
              </h2>
            </div>
            <div className="divide-y divide-gray-100">
              {data.proximos_vencimientos.map((v, i) => (
                <div key={i} className="flex items-center justify-between px-5 py-3.5">
                  <p className="text-sm text-gray-700">{v.descripcion}</p>
                  <div className="text-right flex-shrink-0">
                    <p className={cn(
                      'text-sm font-medium',
                      v.dias_restantes <= 15 ? 'text-red-600' :
                      v.dias_restantes <= 30 ? 'text-amber-600' :
                      'text-gray-600'
                    )}>
                      {v.dias_restantes} días
                    </p>
                    <p className="text-xs text-gray-400">{formatFechaCorta(v.fecha)}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {data?.ultimo_ceal && (
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h2 className="text-sm font-semibold text-gray-900 mb-3">
              Diagnóstico CEAL-SM
            </h2>
            <div className="flex items-start gap-3">
              <span className={cn(
                'text-sm px-3 py-1 rounded-full font-medium flex-shrink-0',
                data.ultimo_ceal.estado === 'alto'  ? 'bg-red-100 text-red-700' :
                data.ultimo_ceal.estado === 'medio' ? 'bg-amber-100 text-amber-700' :
                'bg-green-100 text-green-700'
              )}>
                Riesgo {data.ultimo_ceal.estado}
              </span>
              <div>
                <p className="text-xs text-gray-500 mb-1">
                  Aplicado el {formatFechaCorta(data.ultimo_ceal.fecha)}
                </p>
                <p className="text-sm text-gray-700 leading-relaxed">
                  {data.ultimo_ceal.descripcion_consecuencia}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}