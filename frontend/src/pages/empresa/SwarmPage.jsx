// frontend/src/pages/empresa/SwarmPage.jsx

import SwarmCanvas from "@/components/swarm/SwarmCanvas"
import SwarmMiniControls from "@/components/swarm/SwarmMiniControls"
import SwarmControls from "@/components/swarm/SwarmControls"
import { useSwarmStream } from "@/hooks/useSwarmStream"
import { useAuthStore } from "@/lib/store"

export default function SwarmPage() {
  const { snapshot, connected, isPaused, isComplete, pause, resume, reset, applyFactors } = useSwarmStream()
  const perfilEmpresa = useAuthStore((s) => s.perfilEmpresa)

  return (
    <div className="relative w-full h-screen overflow-hidden bg-gray-100">
      <SwarmCanvas snapshot={snapshot} />
      
      {/* Controles minimalistas no invasivos */}
      <SwarmMiniControls 
        isPaused={isPaused}
        isComplete={isComplete}
        onPause={pause}
        onResume={resume}
        onReset={reset}
      />
      
      {/* Panel de parámetros (solo para perfiles autorizados) */}
      {(perfilEmpresa?.perfil === "A" || perfilEmpresa?.perfil === "D") && (
        <SwarmControls onApplyFactors={applyFactors} />
      )}
      
      {!connected && (
        <div className="absolute inset-0 flex items-center justify-center bg-black/50 z-50">
          <div className="bg-white rounded-xl px-6 py-4 text-gray-800">
            Conectando con el servidor...
          </div>
        </div>
      )}
    </div>
  )
}