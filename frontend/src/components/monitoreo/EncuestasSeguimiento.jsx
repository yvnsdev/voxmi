import { useResultadosEncuesta } from '@/hooks/useMonitoreo'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { REFERENTES_ENCUESTA } from '@/constants/lenguaje'
import { EmptyState } from '@/components/shared/EmptyState'
import { AlertCircle, TrendingUp, TrendingDown, Minus, Activity, Calendar } from 'lucide-react'

/**
 * VIZ-RRHH-I2 — Encuestas de seguimiento con referente.
 *
 * REGLA DE LENGUAJE:
 * - Usar siempre "encuesta de seguimiento", nunca "micropulso" ni "pulso"
 * - Los valores dimensionales usan nombres completos desde DIMENSIONES
 * - El referente siempre declarado con su fuente
 * - Advertencia visible cuando referente es benchmark 2023
 */
export function EncuestasSeguimiento({ orgId: orgIdProp }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore
  const perfilEmpresa = useAuthStore((s) => s.perfilEmpresa)
  const perfil = perfilEmpresa?.perfil || 'D'

  const { data, isLoading } = useResultadosEncuesta(orgId)

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-52 mb-4" />
        {[1,2,3].map(i => (
          <div key={i} className="flex items-center gap-4 mb-4">
            <Skeleton className="h-4 w-32" />
            <Skeleton className="h-4 flex-1" />
            <Skeleton className="h-4 w-16" />
          </div>
        ))}
      </div>
    )
  }

  if (!data?.disponible) {
    const mensajePorPerfil = {
      A: 'Las encuestas de seguimiento se activarán cuando haya medidas en ejecución.',
      B: 'Las encuestas de seguimiento estarán disponibles cuando la OAL prescriba las medidas.',
      C: 'Las encuestas de seguimiento usarán el diagnóstico CEAL-SM como referente cuando lo cargue.',
      D: 'Las encuestas de seguimiento estarán disponibles una vez que inicie el proceso de vigilancia.'
    }

    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Encuestas de seguimiento</h2>
        </div>
        <EmptyState
          icono={Activity}
          titulo={data?.mensaje || 'Sin encuestas de seguimiento aún'}
          descripcion={mensajePorPerfil[perfil] || data?.mensaje}
        />
        {data?.referente_descripcion && (
          <div className="px-5 pb-5">
            <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
              <p className="text-xs text-gray-500">Referente que se usará: {data.referente_descripcion}</p>
              {data.advertencia_referente && (
                <p className="text-xs text-amber-600 mt-1">{data.advertencia_referente}</p>
              )}
            </div>
          </div>
        )}
      </div>
    )
  }

  const dimensiones = data.dimensiones || []
  const referenteConfig = REFERENTES_ENCUESTA[data.referente] || REFERENTES_ENCUESTA.benchmark_sectorial

  const iconoTendencia = (tendencia) => {
    if (tendencia === 'aumentando') return <TrendingUp size={14} className="text-red-500 flex-shrink-0" />
    if (tendencia === 'disminuyendo') return <TrendingDown size={14} className="text-green-500 flex-shrink-0" />
    return <Minus size={14} className="text-gray-400 flex-shrink-0" />
  }

  const colorTendencia = (tendencia) => {
    if (tendencia === 'aumentando') return 'text-red-600'
    if (tendencia === 'disminuyendo') return 'text-green-600'
    return 'text-gray-500'
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900">Encuestas de seguimiento</h2>
          <span className="text-xs text-gray-400">{data.periodo?.mes}/{data.periodo?.año}</span>
        </div>
        <p className="text-xs text-gray-400 mt-1">{data.referente_descripcion}</p>
      </div>

      <div className="p-5 space-y-4">
        {data.advertencia_referente && (
          <div className="flex items-start gap-2 p-3 bg-amber-50 border border-amber-200 rounded-lg">
            <AlertCircle size={14} className="text-amber-500 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-amber-700">{data.advertencia_referente}</p>
          </div>
        )}

        {data.mensaje_general && (
          <p className="text-sm text-gray-700 font-medium">{data.mensaje_general}</p>
        )}

        {/* Próxima encuesta programada */}
        {data.proxima_encuesta && (
          <div className="flex items-center gap-2 p-3 bg-cyan-50 border border-cyan-200 rounded-lg">
            <Calendar size={14} className="text-cyan-600 flex-shrink-0" />
            <p className="text-xs text-cyan-700">
              Próxima encuesta de seguimiento: {data.proxima_encuesta}
            </p>
          </div>
        )}

        <div className="space-y-3">
          <div className="grid grid-cols-12 gap-2 text-xs text-gray-400 font-medium uppercase tracking-wide">
            <div className="col-span-4">Área</div>
            <div className="col-span-3 text-center">Este mes</div>
            <div className="col-span-3 text-center">Referente</div>
            <div className="col-span-2 text-right">Tendencia</div>
          </div>

          {dimensiones.map((dim) => (
            <div key={dim.nombre} className="grid grid-cols-12 gap-2 items-start py-2 border-b border-gray-100 last:border-0">
              <div className="col-span-4">
                <p className="text-sm font-medium text-gray-900">{dim.nombre}</p>
                {dim.interpretacion && (
                  <p className="text-xs text-gray-500 mt-0.5 leading-relaxed">{dim.interpretacion}</p>
                )}
              </div>
              <div className="col-span-3 text-center">
                <span className="text-sm font-semibold text-gray-900">{dim.valor_actual?.toFixed(1) ?? '—'}</span>
              </div>
              <div className="col-span-3 text-center">
                <span className="text-sm text-gray-500">{dim.valor_referente?.toFixed(1) ?? '—'}</span>
              </div>
              <div className="col-span-2 flex items-center justify-end gap-1">
                {iconoTendencia(dim.tendencia)}
                <span className={cn('text-xs', colorTendencia(dim.tendencia))}>
                  {dim.tendencia === 'aumentando' ? 'Sube' : dim.tendencia === 'disminuyendo' ? 'Baja' : 'Estable'}
                </span>
              </div>
            </div>
          ))}
        </div>

        <div className="pt-2 border-t border-gray-100">
          <p className="text-xs text-gray-400">
            <strong>Referente:</strong> {referenteConfig.descripcion || data.referente_descripcion}
          </p>
        </div>
      </div>
    </div>
  )
}