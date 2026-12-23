import { Button } from '@/components/ui/button'

export function EmptyState({ titulo, descripcion, accion, onAccion, icono: Icono }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-6 text-center">
      {Icono && (
        <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mb-4">
          <Icono size={22} className="text-gray-400" />
        </div>
      )}
      <h3 className="text-sm font-medium text-gray-900 mb-1">{titulo}</h3>
      {descripcion && <p className="text-sm text-gray-500 max-w-sm mb-4">{descripcion}</p>}
      {accion && onAccion && (
        <Button variant="outline" size="sm" onClick={onAccion}>
          {accion}
        </Button>
      )}
    </div>
  )
}

export function EstadoParcial({ mensaje, accion, onAccion }) {
  return (
    <div className="flex items-start gap-3 p-4 bg-amber-50 border border-amber-200 rounded-lg">
      <div className="w-5 h-5 bg-amber-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
        <span className="text-amber-600 text-xs font-bold">!</span>
      </div>
      <div className="flex-1">
        <p className="text-sm text-amber-800">{mensaje}</p>
        {accion && onAccion && (
          <button onClick={onAccion} className="text-xs text-amber-700 underline mt-1 hover:no-underline">
            {accion}
          </button>
        )}
      </div>
    </div>
  )
}