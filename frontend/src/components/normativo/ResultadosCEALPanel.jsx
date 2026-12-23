// frontend/src/components/normativo/ResultadosCEALPanel.jsx

import { useResultadosCEAL } from '@/hooks/useCicloVigilancia'
import { useAuthStore } from '@/lib/store'
import { EmptyState } from '@/components/shared/EmptyState'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { formatFechaCorta } from '@/lib/utils'
import { FileText, Shield, AlertTriangle } from 'lucide-react'
import { useState } from 'react'
import { CargaCEALModal } from './CargaCEALModal'

/**
 * VIZ-RRHH-N2 — Resultados del diagnóstico CEAL-SM.
 *
 * Tres estados:
 * - Completo: 12 dimensiones rankeadas de mayor a menor riesgo
 * - Parcial: imposible (o hay CEAL o no hay)
 * - Vacío: mensaje con acción de cargar CEAL-SM
 */
export function ResultadosCEALPanel({ orgId: orgIdProp, modoOAL = false }) {
  const orgIdStore = useAuthStore((s) => s.getOrgId())
  const orgId = orgIdProp || orgIdStore
  const [pestañaActiva, setPestañaActiva] = useState('dimensiones')
  const [modalCargaCEAL, setModalCargaCEAL] = useState(false)

  const { data, isLoading } = useResultadosCEAL(orgId)

  console.log('[ResultadosCEALPanel] Data recibida:', data)
  console.log('[ResultadosCEALPanel] Dimensiones:', data?.dimensiones)
  console.log('[ResultadosCEALPanel] Data keys:', Object.keys(data || {}))
  console.log('[ResultadosCEALPanel] Data completo:', JSON.stringify(data, null, 2))

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-44 mb-4" />
        {[1,2,3,4,5].map(i => (
          <div key={i} className="flex items-center gap-3 mb-3">
            <Skeleton className="h-3 w-28" />
            <Skeleton className="h-3 flex-1" />
          </div>
        ))}
      </div>
    )
  }

  if (!data?.disponible) {
    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Diagnóstico CEAL-SM</h2>
        </div>
        <EmptyState
          icono={FileText}
          titulo="El cuestionario CEAL-SM aún no ha sido aplicado"
          descripcion={data?.mensaje || 'Aplique el cuestionario para obtener el diagnóstico de su organización.'}
          accion={!modoOAL ? 'Cargar cuestionario CEAL-SM' : null}
          onAccion={!modoOAL ? () => setModalCargaCEAL(true) : null}
        />
        {modalCargaCEAL && (
          <CargaCEALModal open={modalCargaCEAL} onClose={() => setModalCargaCEAL(false)} />
        )}
      </div>
    )
  }

  const resultado = data.resultado_ct
  const dimensiones = data.dimensiones || []
  const protectores = data.factores_protectores || []

  console.log('[ResultadosCEALPanel] Dimensiones a renderizar:', dimensiones.length)

  const colorResultado = {
    bajo:  'text-green-700 bg-green-50 border-green-200',
    medio: 'text-amber-700 bg-amber-50 border-amber-200',
    alto:  'text-red-700 bg-red-50 border-red-200',
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-gray-900">Diagnóstico CEAL-SM</h2>
            <p className="text-xs text-gray-400 mt-0.5">
              {formatFechaCorta(data.fecha_aplicacion)} · {data.n_respuestas} respuestas
            </p>
          </div>
          <span className={cn(
            'text-xs px-3 py-1 rounded-full border font-semibold flex-shrink-0',
            colorResultado[resultado?.estado || 'bajo']
          )}>
            Riesgo {resultado?.estado}
          </span>
        </div>

        {resultado?.descripcion && (
          <p className="text-xs text-gray-600 mt-2 leading-relaxed bg-gray-50 rounded-lg px-3 py-2">
            {resultado.descripcion}
          </p>
        )}
      </div>

      <div className="flex border-b border-gray-100">
        {[
          { key: 'dimensiones', label: '12 dimensiones' },
          { key: 'protectores', label: `Factores protectores (${protectores.length})` },
        ].map(tab => (
          <button
            key={tab.key}
            onClick={() => setPestañaActiva(tab.key)}
            className={cn(
              'flex-1 py-2.5 text-xs font-medium transition-colors',
              pestañaActiva === tab.key
                ? 'text-voxmi-700 border-b-2 border-voxmi-600'
                : 'text-gray-500 hover:text-gray-700'
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="p-5">
        {pestañaActiva === 'dimensiones' && (
          <DimensionesBarras dimensiones={dimensiones} />
        )}
        {pestañaActiva === 'protectores' && (
          <FactoresProtectores protectores={protectores} />
        )}
      </div>

      {modalCargaCEAL && (
        <CargaCEALModal open={modalCargaCEAL} onClose={() => setModalCargaCEAL(false)} />
      )}
    </div>
  )
}

function DimensionesBarras({ dimensiones }) {
  const rankeadas = [...dimensiones].sort(
    (a, b) => b.pct_riesgo_alto - a.pct_riesgo_alto
  )

  const getJerarquia = (pct) => {
    if (pct >= 50) return 'critica'
    if (pct >= 20) return 'media'
    return 'baja'
  }

  const getNivelRiesgo = (pct_bajo, pct_medio, pct_alto) => {
    if (pct_alto >= 50) return 'alto'
    if (pct_alto >= 20) return 'medio'
    if (pct_bajo >= 50) return 'bajo'
    if (pct_medio >= 50) return 'medio'
    return 'bajo'
  }

  const configJerarquia = {
    critica: {
      barra: 'h-3',
      color: 'bg-red-500',
      texto: 'text-red-700 font-semibold',
      icono: true,
      nivel: 'alto'
    },
    media: {
      barra: 'h-2.5',
      color: 'bg-amber-400',
      texto: 'text-amber-700 font-medium',
      icono: false,
      nivel: 'medio'
    },
    baja: {
      barra: 'h-2',
      color: 'bg-gray-300',
      texto: 'text-gray-500',
      icono: false,
      nivel: 'bajo'
    }
  }

  const nivelConfig = {
    alto: { texto: 'text-red-600 font-medium', label: 'Riesgo alto' },
    medio: { texto: 'text-amber-600', label: 'Riesgo medio' },
    bajo: { texto: 'text-gray-400', label: 'Riesgo bajo' }
  }

  return (
    <div className="space-y-3">
      {rankeadas.map((dim) => {
        const jerarquia = getJerarquia(dim.pct_riesgo_alto)
        const config = configJerarquia[jerarquia]
        const nivel = getNivelRiesgo(dim.pct_riesgo_bajo, dim.pct_riesgo_medio, dim.pct_riesgo_alto)
        const nivelLabel = nivelConfig[nivel].label
        const nivelTexto = nivelConfig[nivel].texto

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
              <span className={cn('text-xs', nivelTexto)}>
                {nivelLabel}
              </span>
            </div>
            <div className={cn(
              'flex rounded-full overflow-hidden bg-gray-100',
              config.barra
            )}>
              <div
                className="bg-green-400"
                style={{ width: `${dim.pct_riesgo_bajo}%` }}
              />
              <div
                className="bg-amber-400"
                style={{ width: `${dim.pct_riesgo_medio}%` }}
              />
              <div
                className={config.color}
                style={{ width: `${dim.pct_riesgo_alto}%` }}
              />
            </div>
          </div>
        )
      })}

      <div className="flex items-center gap-4 pt-2 border-t border-gray-100 mt-2">
        {[
          { color: 'bg-green-400', label: 'Riesgo bajo' },
          { color: 'bg-amber-400', label: 'Riesgo medio' },
          { color: 'bg-red-500',   label: 'Riesgo alto' },
        ].map(item => (
          <div key={item.label} className="flex items-center gap-1.5">
            <span className={cn('w-2.5 h-2.5 rounded-sm', item.color)} />
            <span className="text-xs text-gray-400">{item.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

function FactoresProtectores({ protectores }) {
  if (protectores.length === 0) {
    return (
      <p className="text-sm text-gray-500 text-center py-4">
        No se identificaron factores protectores en este diagnóstico.
      </p>
    )
  }

  return (
    <div className="space-y-3">
      <p className="text-xs text-gray-500 mb-3">
        Áreas donde la mayoría de los trabajadores está bien:
      </p>
      {protectores.map((p) => (
        <div key={p.nombre} className="flex items-center gap-3">
          <div className="w-7 h-7 bg-green-50 rounded-lg flex items-center justify-center flex-shrink-0">
            <Shield size={14} className="text-green-600" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-900">{p.nombre}</p>
            <p className="text-xs text-green-600">
              El {p.porcentaje_riesgo_bajo.toFixed(0)}% está bien en esta área
            </p>
          </div>
        </div>
      ))}
    </div>
  )
}