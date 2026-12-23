import { useTimeline } from '@/hooks/useMonitoreo'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { CheckSquare, Calendar, AlertTriangle, TrendingUp } from 'lucide-react'

/**
 * Sección 4 — Línea de tiempo de medidas y encuestas.
 * 
 * Scroll horizontal con eventos mensuales:
 * ● Medida verificada  ◉ Encuesta realizada  ○ Encuesta programada  ◆ Verificación programada
 */
export function TimelineMedidasEncuestas() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const { data, isLoading } = useTimeline(orgId)

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-48 mb-4" />
        <Skeleton className="h-24 w-full rounded-lg" />
      </div>
    )
  }

  const eventos = data?.eventos || []
  const proximoVencimiento = data?.proximo_vencimiento

  if (eventos.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <p className="text-sm text-gray-500 text-center py-8">
          Sin eventos registrados aún.
        </p>
      </div>
    )
  }

  // Agrupar eventos por mes
  const meses = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
  
  const eventosPorMes = {}
  eventos.forEach(evento => {
    const fecha = evento.fecha ? new Date(evento.fecha) : null
    const clave = fecha ? `${fecha.getFullYear()}-${fecha.getMonth()}` : 'sin-fecha'
    if (!eventosPorMes[clave]) eventosPorMes[clave] = []
    eventosPorMes[clave].push(evento)
  })

  const mesesOrdenados = Object.keys(eventosPorMes).sort()

  const iconoEvento = (tipo) => {
    switch (tipo) {
      case 'medida_verificada': return <CheckSquare size={12} className="text-green-600" />
      case 'medida_prescrita': return <CheckSquare size={12} className="text-blue-600" />
      case 'encuesta_realizada': return <TrendingUp size={12} className="text-cyan-600" />
      case 'encuesta_programada': return <Calendar size={12} className="text-gray-400" />
      case 'verificacion_programada': return <AlertTriangle size={12} className="text-amber-500" />
      default: return <Calendar size={12} className="text-gray-400" />
    }
  }

  const colorFondo = (tipo) => {
    switch (tipo) {
      case 'medida_verificada': return 'bg-green-50 border-green-200'
      case 'medida_prescrita': return 'bg-blue-50 border-blue-200'
      case 'encuesta_realizada': return 'bg-cyan-50 border-cyan-200'
      case 'encuesta_programada': return 'bg-gray-50 border-gray-200'
      case 'verificacion_programada': return 'bg-amber-50 border-amber-200'
      default: return 'bg-gray-50 border-gray-200'
    }
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <h2 className="text-sm font-semibold text-gray-900">Línea de tiempo</h2>
        <p className="text-xs text-gray-400 mt-0.5">Medidas y encuestas de seguimiento</p>
      </div>

      {/* Scroll horizontal */}
      <div className="p-5 overflow-x-auto">
        <div className="flex gap-3 min-w-max">
          {mesesOrdenados.map((clave) => {
            const evts = eventosPorMes[clave]
            const [año, mes] = clave.split('-')
            const nombreMes = meses[parseInt(mes)]

            return (
              <div key={clave} className="flex-shrink-0 w-24">
                <p className="text-xs font-medium text-gray-500 mb-2">{nombreMes}</p>
                <div className="space-y-1.5">
                  {evts.map((evt, i) => (
                    <div
                      key={i}
                      className={cn(
                        'flex items-center gap-1.5 px-2 py-1 rounded-lg border text-xs',
                        colorFondo(evt.tipo)
                      )}
                      title={evt.descripcion}
                    >
                      {iconoEvento(evt.tipo)}
                      <span className="text-gray-700 truncate">
                        {evt.tipo === 'encuesta_realizada' ? `${evt.n_respuestas}r` :
                         evt.tipo === 'encuesta_programada' ? 'Prog.' :
                         evt.descripcion?.substring(0, 15)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Leyenda */}
      <div className="px-5 pb-4 flex items-center gap-4 text-xs text-gray-400">
        <div className="flex items-center gap-1">
          <CheckSquare size={10} className="text-green-600" /> Medida verificada
        </div>
        <div className="flex items-center gap-1">
          <TrendingUp size={10} className="text-cyan-600" /> Encuesta realizada
        </div>
        <div className="flex items-center gap-1">
          <Calendar size={10} className="text-gray-400" /> Programada
        </div>
      </div>

      {/* Próximo vencimiento */}
      {proximoVencimiento && (
        <div className="px-5 pb-4">
          <div className="flex items-center gap-2 p-3 bg-amber-50 border border-amber-200 rounded-lg">
            <AlertTriangle size={14} className="text-amber-600 flex-shrink-0" />
            <p className="text-xs text-amber-700">
              Próximo vencimiento: {proximoVencimiento.descripcion} · {proximoVencimiento.fecha}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}