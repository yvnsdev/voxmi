export function TopBar({ titulo, subtitulo, badge, alertas = 0, acciones }) {
  return (
    <div className="flex items-center justify-between px-6 py-4 bg-white border-b border-gray-200 sticky top-0 z-10">
      <div>
        <h1 className="text-base font-semibold text-gray-900">{titulo}</h1>
        {subtitulo && (
          <p className="text-sm text-gray-500 mt-0.5">{subtitulo}</p>
        )}
      </div>
      <div className="flex items-center gap-3">
        {badge}
        {alertas > 0 && (
          <span className="flex items-center gap-1.5 px-3 py-1.5 bg-red-50 text-red-700 border border-red-200 rounded-full text-xs font-medium">
            <span className="w-1.5 h-1.5 bg-red-500 rounded-full" />
            {alertas} {alertas === 1 ? 'alerta activa' : 'alertas activas'}
          </span>
        )}
        {acciones}
      </div>
    </div>
  )
}