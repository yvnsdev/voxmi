import { useState } from 'react'
import { cn } from '@/lib/utils'
import { ChevronRight } from 'lucide-react'

const colorPrioridad = (nivel) => {
  if (nivel <= 2) return 'bg-red-500'
  if (nivel === 3) return 'bg-red-400'
  if (nivel <= 5) return 'bg-amber-400'
  if (nivel === 6) return 'bg-gray-300'
  return 'bg-green-400'
}

const colorFilaPrioridad = (nivel, urgente) => {
  if (!urgente) return ''
  if (nivel <= 2) return 'bg-red-50 hover:bg-red-100'
  if (nivel === 3) return 'bg-amber-50 hover:bg-amber-100'
  return ''
}

const LABELS_CEAL = {
  alto:  { texto: 'Alto',  clase: 'text-red-700 bg-red-50' },
  medio: { texto: 'Medio', clase: 'text-amber-700 bg-amber-50' },
  bajo:  { texto: 'Bajo',  clase: 'text-green-700 bg-green-50' },
}

export function TablaEmpresas({ empresas, onSeleccionar }) {
  const [filtroActivo, setFiltroActivo] = useState('todas')

  const filtros = [
    { key: 'todas',     label: 'Todas' },
    { key: 'urgentes',  label: 'Urgentes' },
    { key: 'sin_ceal',  label: 'Sin diagnóstico' },
  ]

  const empresasFiltradas = empresas.filter(e => {
    if (filtroActivo === 'urgentes') return e.prioridad_atencion?.urgente
    if (filtroActivo === 'sin_ceal') return !e.ultimo_riesgo
    return true
  })

  return (
    <div>
      <div className="flex gap-2 px-5 py-3 border-b border-gray-100">
        {filtros.map(f => (
          <button
            key={f.key}
            onClick={() => setFiltroActivo(f.key)}
            className={cn(
              'text-xs px-3 py-1.5 rounded-full border transition-colors',
              filtroActivo === f.key
                ? 'bg-voxmi-700 text-white border-voxmi-700'
                : 'text-gray-600 border-gray-200 hover:border-gray-300'
            )}
          >
            {f.label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-12 gap-3 px-5 py-2 text-xs font-medium text-gray-400 uppercase tracking-wide border-b border-gray-100">
        <div className="col-span-1"></div>
        <div className="col-span-4">Empresa</div>
        <div className="col-span-2">Diagnóstico</div>
        <div className="col-span-3">Estado del proceso</div>
        <div className="col-span-2">Urgencia</div>
      </div>

      <div className="divide-y divide-gray-100">
        {empresasFiltradas.map((empresa) => {
          const prioridad = empresa.prioridad_atencion
          const cealInfo = LABELS_CEAL[empresa.ultimo_riesgo]

          return (
            <button
              key={empresa.id}
              onClick={() => onSeleccionar(empresa)}
              className={cn(
                'w-full grid grid-cols-12 gap-3 px-5 py-3.5 text-left transition-colors',
                'hover:bg-gray-50',
                colorFilaPrioridad(prioridad?.nivel, prioridad?.urgente)
              )}
            >
              <div className="col-span-1 flex items-center">
                <span className={cn('w-2.5 h-2.5 rounded-full', colorPrioridad(prioridad?.nivel || 7))} />
              </div>
              <div className="col-span-4">
                <p className="text-sm font-medium text-gray-900 truncate">{empresa.razon_social}</p>
                <p className="text-xs text-gray-400 mt-0.5">{empresa.rubro}</p>
              </div>
              <div className="col-span-2 flex items-center">
                {cealInfo ? (
                  <span className={cn('text-xs px-2 py-0.5 rounded-full font-medium', cealInfo.clase)}>
                    {cealInfo.texto}
                  </span>
                ) : (
                  <span className="text-xs text-gray-400">Sin diagnóstico</span>
                )}
              </div>
              <div className="col-span-3 flex items-center">
                {empresa.hitos_vencidos > 0 ? (
                  <span className="text-xs text-red-600">
                    {empresa.hitos_vencidos} plazo{empresa.hitos_vencidos > 1 ? 's' : ''} vencido{empresa.hitos_vencidos > 1 ? 's' : ''}
                  </span>
                ) : (
                  <span className="text-xs text-gray-500">
                    {empresa.estado_comite === 'activo' ? 'Comité activo' :
                     empresa.estado_comite === 'no_constituido' ? 'Sin comité' :
                     'Al día'}
                  </span>
                )}
              </div>
              <div className="col-span-2 flex items-center justify-between">
                <span className={cn(
                  'text-xs px-2 py-0.5 rounded-full font-medium',
                  prioridad?.urgente ? 'bg-red-100 text-red-700' :
                  prioridad?.nivel <= 5 ? 'bg-amber-50 text-amber-700' :
                  'bg-green-50 text-green-700'
                )}>
                  {prioridad?.etiqueta || 'Al día'}
                </span>
                <ChevronRight size={14} className="text-gray-300" />
              </div>
            </button>
          )
        })}
      </div>
    </div>
  )
}