// frontend/src/components/swarm/SwarmLegend.jsx

export default function SwarmLegend() {
  return (
    <div className="absolute bottom-5 left-5 z-30 rounded-xl bg-white/90 backdrop-blur-sm border border-gray-200 px-4 py-3 shadow-md">
      <div className="text-xs font-semibold text-gray-500 mb-2">Leyenda</div>
      <div className="flex flex-wrap gap-3 text-xs">
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-full bg-green-500" />
          <span className="text-gray-600">🌿 Estable</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-full bg-yellow-500" />
          <span className="text-gray-600">⚠️ Alerta</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-full bg-orange-500" />
          <span className="text-gray-600">🔥 Riesgo</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-full bg-red-500" />
          <span className="text-gray-600">💀 Crítico</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-full bg-purple-500" />
          <span className="text-gray-600">⚡ Urgente</span>
        </div>
      </div>
    </div>
  )
}