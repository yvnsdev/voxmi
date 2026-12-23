// frontend/src/components/swarm/SwarmMiniControls.jsx

export default function SwarmMiniControls({ isPaused, isComplete, onPause, onResume, onReset }) {
  return (
    <div className="fixed bottom-5 left-5 z-40 flex gap-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg px-3 py-2 border border-gray-200">
      {isComplete ? (
        <button
          onClick={onReset}
          className="w-8 h-8 rounded-full bg-green-500 hover:bg-green-600 text-white flex items-center justify-center text-sm"
          title="Reiniciar simulación"
        >
          ⟳
        </button>
      ) : isPaused ? (
        <button
          onClick={onResume}
          className="w-8 h-8 rounded-full bg-green-500 hover:bg-green-600 text-white flex items-center justify-center text-sm"
          title="Reanudar"
        >
          ▶
        </button>
      ) : (
        <button
          onClick={onPause}
          className="w-8 h-8 rounded-full bg-gray-500 hover:bg-gray-600 text-white flex items-center justify-center text-sm"
          title="Pausar"
        >
          ⏸
        </button>
      )}
      
      <button
        onClick={onReset}
        className="w-8 h-8 rounded-full bg-amber-500 hover:bg-amber-600 text-white flex items-center justify-center text-sm"
        title="Reiniciar"
      >
        ⟳
      </button>
      
      <div className="text-xs text-gray-500 ml-1 px-2 flex items-center">
        {isComplete ? "✅ Completada" : isPaused ? "⏸ Pausado" : "▶ Simulando..."}
      </div>
    </div>
  )
}