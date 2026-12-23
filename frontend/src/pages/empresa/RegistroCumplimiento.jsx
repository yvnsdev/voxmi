import { useState } from 'react'
import { useAuthStore } from '@/lib/store'
import { useExpediente } from '@/hooks/useExpediente'
import { useTrazabilidad } from '@/hooks/useMonitoreo'
import { TopBar } from '@/components/shared/TopBar'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { formatFechaCorta } from '@/lib/utils'
import { GeneradorExpedientePDF } from '@/components/expediente/GeneradorExpedientePDF'
import { FileText, Users, ClipboardList, CheckSquare, Calendar, AlertTriangle, Filter, Download, Shield, TrendingDown, TrendingUp } from 'lucide-react'

const CONFIG_CATEGORIA = {
  'Proceso de vigilancia': { icono: Calendar,     color: 'bg-voxmi-100 text-voxmi-700' },
  'Comité':                { icono: Users,        color: 'bg-purple-100 text-purple-700' },
  'Diagnóstico CEAL-SM':   { icono: ClipboardList, color: 'bg-blue-100 text-blue-700' },
  'Análisis participativo':{ icono: Users,        color: 'bg-indigo-100 text-indigo-700' },
  'Medidas':               { icono: CheckSquare,  color: 'bg-amber-100 text-amber-700' },
  'Hitos normativos':      { icono: AlertTriangle, color: 'bg-red-100 text-red-700' },
  'Encuesta de seguimiento':{ icono: TrendingUp,   color: 'bg-cyan-100 text-cyan-700' },
}

const COLOR_ESTADO = {
  cumplido: 'text-green-600',
  pendiente: 'text-amber-600',
  vencido:  'text-red-600',
  parcial:  'text-amber-500',
}

export default function RegistroCumplimiento() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [filtroCategoria, setFiltroCategoria] = useState('todas')
  const [incluirSeguimiento, setIncluirSeguimiento] = useState(false)
  const [mostrarGenerador, setMostrarGenerador] = useState(false)
  const [tipoDescarga, setTipoDescarga] = useState('completo')

  const { data, isLoading } = useExpediente(orgId, { incluir_seguimiento: incluirSeguimiento })
  const { data: trazabilidad } = useTrazabilidad(orgId)

  const linea = data?.linea_tiempo || []
  const resumen = data?.resumen_cumplimiento

  const lineaFiltrada = filtroCategoria === 'todas'
    ? linea
    : linea.filter(e => e.categoria === filtroCategoria)

  const categorias = [...new Set(linea.map(e => e.categoria))]

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Registro de cumplimiento"
        subtitulo="Historial completo del proceso de vigilancia normativa"
        acciones={
          <div className="flex items-center gap-2">
            <select
              value={tipoDescarga}
              onChange={(e) => setTipoDescarga(e.target.value)}
              className="text-xs border border-gray-200 rounded-lg px-2 py-1.5"
            >
              <option value="completo">Expediente completo</option>
              <option value="medidas">Solo medidas y evidencias</option>
              <option value="ceal">Solo diagnóstico CEAL-SM</option>
            </select>
            <Button
              size="sm"
              className="bg-voxmi-700 hover:bg-voxmi-600"
              onClick={() => setMostrarGenerador(true)}
            >
              <Download size={14} className="mr-1.5" />
              Descargar
            </Button>
          </div>
        }
      />

      <div className="flex-1 overflow-auto p-6 space-y-6">
        {/* Resumen de cumplimiento */}
        {isLoading ? (
          <Skeleton className="h-24 w-full rounded-xl" />
        ) : resumen && (
          <div className={cn(
            'rounded-xl border p-5',
            resumen.estado === 'CUMPLE'    ? 'bg-green-50 border-green-200' :
            resumen.estado === 'INCUMPLE'  ? 'bg-red-50 border-red-200' :
                                             'bg-amber-50 border-amber-200'
          )}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-gray-900">
                  {resumen.estado === 'CUMPLE'   ? 'La organización está al día con sus obligaciones' :
                   resumen.estado === 'INCUMPLE' ? 'La organización presenta incumplimientos normativos' :
                   'La organización tiene obligaciones pendientes'}
                </p>
                <p className="text-xs text-gray-500 mt-1">
                  {resumen.cumplidos} de {resumen.total} hitos cumplidos
                  {resumen.vencidos > 0 && ` · ${resumen.vencidos} vencidos`}
                </p>
              </div>
              <div className="text-right">
                <p className="text-2xl font-bold text-gray-900">{resumen.porcentaje}%</p>
                <p className="text-xs text-gray-400">cumplimiento</p>
              </div>
            </div>
            <div className="mt-3 h-1.5 bg-white bg-opacity-60 rounded-full overflow-hidden">
              <div
                className={cn(
                  'h-full rounded-full transition-all',
                  resumen.estado === 'CUMPLE'   ? 'bg-green-500' :
                  resumen.estado === 'INCUMPLE' ? 'bg-red-500' : 'bg-amber-500'
                )}
                style={{ width: `${resumen.porcentaje}%` }}
              />
            </div>
          </div>
        )}

        {/* Trazabilidad: Diagnóstico → Medida → Verificación → Impacto */}
        {trazabilidad?.disponible && (
          <div className="bg-white rounded-xl border border-gray-200">
            <div className="px-5 py-4 border-b border-gray-100">
              <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
                <Shield size={15} className="text-voxmi-600" />
                Trazabilidad del cumplimiento
              </h2>
              <p className="text-xs text-gray-400 mt-0.5">
                Diagnóstico → Medida → Verificación → Impacto
              </p>
            </div>
            <div className="p-5 space-y-3">
              {trazabilidad.trazabilidad?.map((item) => (
                <div key={item.dimension_codigo} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg border border-gray-200">
                  <div className="flex-1">
                    <p className="text-sm font-medium text-gray-900">{item.dimension_nombre}</p>
                    <div className="flex items-center gap-2 mt-1">
                      {item.medida ? (
                        <>
                          <span className="text-xs text-gray-500">
                            Medida: {item.medida.descripcion}
                          </span>
                          <span className={cn(
                            'text-xs px-1.5 py-0.5 rounded-full font-medium',
                            item.medida.estado === 'verificada' ? 'bg-green-100 text-green-700' :
                            item.medida.estado === 'ejecucion' ? 'bg-amber-100 text-amber-700' :
                            'bg-gray-100 text-gray-600'
                          )}>
                            {item.medida.estado}
                          </span>
                          {item.medida.tiene_evidencia && (
                            <span className="text-xs text-voxmi-600">📎 Con evidencia</span>
                          )}
                        </>
                      ) : (
                        <span className="text-xs text-red-500">⚠ Sin medida asignada</span>
                      )}
                    </div>
                    {item.impacto?.mejora && (
                      <div className="flex items-center gap-1 mt-1">
                        <TrendingDown size={12} className="text-green-500" />
                        <span className="text-xs text-green-600">
                          Mejoró {Math.abs(item.impacto.diferencia)} puntos
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              <div className="flex items-center gap-4 pt-2 text-xs text-gray-500">
                <span>{trazabilidad.resumen?.con_medida || 0} con medida</span>
                <span>{trazabilidad.resumen?.con_evidencia || 0} con evidencia</span>
                <span>{trazabilidad.resumen?.con_impacto_positivo || 0} con impacto positivo</span>
              </div>
            </div>
          </div>
        )}

        {/* Filtros */}
        <div className="flex items-center gap-2 flex-wrap">
          <Filter size={14} className="text-gray-400" />
          <button
            onClick={() => setFiltroCategoria('todas')}
            className={cn(
              'text-xs px-3 py-1.5 rounded-full border transition-colors',
              filtroCategoria === 'todas'
                ? 'bg-voxmi-700 text-white border-voxmi-700'
                : 'text-gray-600 border-gray-200 hover:border-gray-300'
            )}
          >
            Todos
          </button>
          {categorias.map(cat => (
            <button
              key={cat}
              onClick={() => setFiltroCategoria(cat)}
              className={cn(
                'text-xs px-3 py-1.5 rounded-full border transition-colors',
                filtroCategoria === cat
                  ? 'bg-voxmi-700 text-white border-voxmi-700'
                  : 'text-gray-600 border-gray-200 hover:border-gray-300'
              )}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Historial cronológico */}
        <div className="bg-white rounded-xl border border-gray-200">
          <div className="px-5 py-4 border-b border-gray-100">
            <h2 className="text-sm font-semibold text-gray-900">Historial cronológico</h2>
            <p className="text-xs text-gray-400 mt-0.5">{lineaFiltrada.length} eventos registrados</p>
          </div>

          {isLoading ? (
            <div className="p-5 space-y-4">
              {[1,2,3,4,5].map(i => (
                <div key={i} className="flex gap-3">
                  <Skeleton className="w-8 h-8 rounded-lg flex-shrink-0" />
                  <div className="flex-1">
                    <Skeleton className="h-4 w-48 mb-1" />
                    <Skeleton className="h-3 w-32" />
                  </div>
                </div>
              ))}
            </div>
          ) : lineaFiltrada.length === 0 ? (
            <div className="p-8 text-center">
              <p className="text-sm text-gray-500">
                No hay eventos registrados{filtroCategoria !== 'todas' ? ` en "${filtroCategoria}"` : ''}.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-gray-100">
              {lineaFiltrada.map((evento, i) => {
                const config = CONFIG_CATEGORIA[evento.categoria] || { icono: FileText, color: 'bg-gray-100 text-gray-600' }
                const IconoEvento = config.icono

                return (
                  <div key={i} className="flex items-start gap-4 px-5 py-4">
                    <div className={cn('w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0', config.color)}>
                      <IconoEvento size={14} />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-gray-900">{evento.descripcion}</p>
                      <div className="flex items-center gap-3 mt-1">
                        <span className="text-xs text-gray-400">{formatFechaCorta(evento.fecha)}</span>
                        <span className="text-xs text-gray-300">·</span>
                        <span className="text-xs text-gray-500">{evento.actor_responsable}</span>
                        {evento.normativa_referencia && (
                          <>
                            <span className="text-xs text-gray-300">·</span>
                            <span className="text-xs text-gray-400 italic">{evento.normativa_referencia}</span>
                          </>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      {evento.tiene_evidencia && (
                        <span className="text-xs px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full">Con evidencia</span>
                      )}
                      <span className={cn('text-xs font-medium capitalize', COLOR_ESTADO[evento.estado] || 'text-gray-500')}>
                        {evento.estado}
                      </span>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </div>

      {mostrarGenerador && (
        <GeneradorExpedientePDF
          orgId={orgId}
          expedienteData={data}
          tipoDescarga={tipoDescarga}
          onClose={() => setMostrarGenerador(false)}
        />
      )}
    </div>
  )
}