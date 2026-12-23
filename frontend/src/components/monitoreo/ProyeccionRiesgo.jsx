import { useProyeccionRiesgo, useEjecutarSimulacion } from '@/hooks/useMonitoreo'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { formatDistancia } from '@/lib/utils'
import { REFERENTES_ENCUESTA } from '@/constants/lenguaje'
import { AlertCircle, RefreshCw, TrendingDown, TrendingUp, Minus } from 'lucide-react'

/**
 * VIZ-RRHH-I1 — Proyección del riesgo: dos escenarios.
 *
 * REGLA DE LENGUAJE (absoluta para este componente):
 * - Nunca mostrar R1, R2, R3, R4, R5 en texto visible al usuario
 * - Nunca mostrar IEP, IGR, ABM, micropulso
 * - Usar siempre el campo "tendencia" del backend (texto en lenguaje simple)
 * - El campo "estado_codigo" es solo para lógica interna (colorear)
 * - El mensaje aclaratorio SIEMPRE visible — nunca en tooltip o colapsado
 */
export function ProyeccionRiesgo({ orgId: orgIdProp }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore

  const { data, isLoading, refetch } = useProyeccionRiesgo(orgId)
  const simMutation = useEjecutarSimulacion(orgId)

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-52 mb-4" />
        <div className="grid grid-cols-2 gap-4">
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-32 rounded-xl" />
        </div>
      </div>
    )
  }

  if (!data?.disponible) {
    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Proyección del riesgo</h2>
        </div>
        <div className="p-6 text-center">
          <div className="w-10 h-10 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
            <RefreshCw size={18} className="text-gray-400" />
          </div>
          <p className="text-sm text-gray-700 font-medium mb-1">
            {data?.mensaje || 'La proyección aún no está disponible'}
          </p>
          <p className="text-xs text-gray-400 mb-4">
            {data?.accion_sugerida || 'Cargue el cuestionario CEAL-SM para activar la proyección'}
          </p>
          <Button
            variant="outline"
            size="sm"
            onClick={() => simMutation.mutate()}
            disabled={simMutation.isPending}
          >
            <RefreshCw size={13} className={cn('mr-1.5', simMutation.isPending && 'animate-spin')} />
            {simMutation.isPending ? 'Calculando...' : 'Calcular proyección'}
          </Button>
        </div>
      </div>
    )
  }

  const colorEscenario = (estadoCodigo) => {
    if (!estadoCodigo) return 'border-gray-200 bg-gray-50'
    if (estadoCodigo.includes('R4')) return 'border-red-300 bg-red-50'
    if (estadoCodigo.includes('R3')) return 'border-orange-300 bg-orange-50'
    if (estadoCodigo.includes('R2')) return 'border-amber-200 bg-amber-50'
    if (estadoCodigo.includes('R5') || estadoCodigo.includes('R1'))
      return 'border-green-300 bg-green-50'
    return 'border-gray-200 bg-gray-50'
  }

  const iconoTendencia = (estadoCodigo) => {
    if (!estadoCodigo) return <Minus size={18} className="text-gray-400" />
    if (estadoCodigo.includes('R4') || estadoCodigo.includes('R3'))
      return <TrendingUp size={18} className="text-red-500" />
    if (estadoCodigo.includes('R5') || estadoCodigo.includes('R1'))
      return <TrendingDown size={18} className="text-green-500" />
    return <Minus size={18} className="text-amber-500" />
  }

  const sinMedidas = data.escenario_sin_medidas
  const conMedidas = data.escenario_con_medidas

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900">Proyección del riesgo</h2>
          <div className="flex items-center gap-2">
            {sinMedidas?.fecha_calculo && (
              <span className="text-xs text-gray-400">
                Actualizada {formatDistancia(sinMedidas.fecha_calculo)}
              </span>
            )}
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7"
              onClick={() => simMutation.mutate()}
              disabled={simMutation.isPending}
              title="Recalcular proyección"
            >
              <RefreshCw size={13} className={cn(simMutation.isPending && 'animate-spin')} />
            </Button>
          </div>
        </div>
        <p className="text-xs text-gray-400 mt-1">Referente: {data.referente_descripcion}</p>
      </div>

      <div className="p-5 space-y-4">
        {data.advertencia_referente && (
          <div className="flex items-start gap-2 p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <AlertCircle size={14} className="text-blue-500 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-blue-700">{data.advertencia_referente}</p>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {sinMedidas && (
            <div className={cn('rounded-xl border-2 p-4', colorEscenario(sinMedidas.estado_codigo))}>
              <div className="flex items-center gap-2 mb-2">
                {iconoTendencia(sinMedidas.estado_codigo)}
                <p className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Sin las medidas</p>
              </div>
              <p className="text-xs text-gray-500 mb-3 leading-relaxed">{sinMedidas.descripcion}</p>
              <p className="text-sm font-medium text-gray-900 leading-relaxed">{sinMedidas.tendencia}</p>
              <p className="text-xs text-gray-400 mt-2">Horizonte: {sinMedidas.horizonte_meses} meses</p>
            </div>
          )}

          {conMedidas && (
            <div className={cn('rounded-xl border-2 p-4', colorEscenario(conMedidas.estado_codigo))}>
              <div className="flex items-center gap-2 mb-2">
                {iconoTendencia(conMedidas.estado_codigo)}
                <p className="text-xs font-semibold text-gray-700 uppercase tracking-wide">Con las medidas</p>
              </div>
              <p className="text-xs text-gray-500 mb-3 leading-relaxed">{conMedidas.descripcion}</p>
              <p className="text-sm font-medium text-gray-900 leading-relaxed">{conMedidas.tendencia}</p>
              <p className="text-xs text-gray-400 mt-2">Horizonte: {conMedidas.horizonte_meses} meses</p>
            </div>
          )}
        </div>

        {data.recomendacion && (
          <div className="flex items-start gap-2 p-3 bg-voxmi-50 border border-voxmi-200 rounded-lg">
            <AlertCircle size={14} className="text-voxmi-600 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-voxmi-700 font-medium">{data.recomendacion}</p>
          </div>
        )}

        <div className="pt-2 border-t border-gray-100">
          <p className="text-xs text-gray-400 leading-relaxed">{data.mensaje_aclaratorio}</p>
        </div>
      </div>
    </div>
  )
}