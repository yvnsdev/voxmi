// frontend/src/hooks/useSwarmStream.js

import { useEffect, useState, useRef } from "react"
import { useAuthStore } from "@/lib/store"

export function useSwarmStream() {
  const [snapshot, setSnapshot] = useState(null)
  const [connected, setConnected] = useState(false)
  const [isPaused, setIsPaused] = useState(false)
  const [isComplete, setIsComplete] = useState(false)
  const socketRef = useRef(null)
  
  const orgId = useAuthStore((s) => s.getOrgId())

  useEffect(() => {
    if (!orgId) return
    
    let ws; // Declarar ws fuera para que sea accesible en onclose
    let reconnectTimeout; // Para almacenar el ID del timeout de reconexión

    const connectWebSocket = () => {
      ws = new WebSocket(`${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/swarm/${orgId}`)
    socketRef.current = ws

    ws.onopen = () => {
      console.log("[SWARM] Conectado")
      setConnected(true)
      setIsComplete(false)
        clearTimeout(reconnectTimeout); // Limpiar cualquier timeout de reconexión pendiente
    }

    ws.onclose = () => {
      console.log("[SWARM] Desconectado")
      setConnected(false)
        // Intentar reconectar después de 3 segundos (Corrección 2)
        reconnectTimeout = setTimeout(() => {
          if (!socketRef.current || socketRef.current.readyState === WebSocket.CLOSED) {
            console.log("[SWARM] Reintentando conexión...")
            connectWebSocket(); // Llamar a la función de conexión para reintentar
    }
        }, 3000) // Reintentar después de 3 segundos
    }

      ws.onerror = (err) => {
        console.error("[SWARM] Error:", err)
        // ws.close() // No cerrar explícitamente en onerror para permitir el onclose normal con reintento
      }

      ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        console.log("[SWARM] Mensaje:", data.type)
        
        if (data.type === "snapshot") {
          setSnapshot(data.data)
          // No cambiar isPaused aquí, solo actualizar snapshot
        } else if (data.type === "simulation_complete") {
                  setIsComplete(true)
                  // ✅ GUARDAR EL SNAPSHOT CON LOS AGENTES
                  if (data.data && data.data.agentes) {
                    setSnapshot(data.data)
                    console.log(`[SWARM] Snapshot actualizado: ${data.data.agentes.length} agentes, mes ${data.data.mes_actual}`)
                  }
                } else if (data.type === "status") {
          // Procesar respuestas de comandos
          if (data.paused !== undefined) {
            setIsPaused(data.paused)
            console.log("[SWARM] Estado pausa actualizado:", data.paused)
          }
          if (data.reset) {
            console.log("[SWARM] Reset confirmado")
            setIsComplete(false)
            setIsPaused(false)
          }
          if (data.factors_applied) {
            console.log("[SWARM] Factores aplicados confirmado")
          }
        }
      } catch (err) {
        console.error("[SWARM] Error parseando:", err)
      }
    }
      }

    connectWebSocket(); // Iniciar la conexión cuando el componente se monta o orgId cambia

    return () => {
      // Limpiar cualquier timeout de reconexión al desmontar o antes de una nueva conexión
      clearTimeout(reconnectTimeout);
    if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
        socketRef.current.close();
    }
  }
  }, [orgId])

  const sendCommand = (command, extra = {}) => {
    if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
      const msg = JSON.stringify({ command, ...extra })
      console.log("[SWARM] Enviando:", command)
      socketRef.current.send(msg)
    } else {
      console.warn("[SWARM] WebSocket no disponible para:", command)
    }
  }

  const pause = () => {
    console.log('[SWARM] ✅ Ejecutando pause()')
    sendCommand("pause")
  }
  const resume = () => {
    console.log('[SWARM] ✅ Ejecutando resume()')
    sendCommand("resume")
  }
  const reset = () => sendCommand("reset")
  
  const applyFactors = (factores) => {
    console.log("[SWARM] Aplicando factores:", factores)
    sendCommand("apply_factors", { factores })
  }

  return { snapshot, connected, isPaused, isComplete, pause, resume, reset, applyFactors }
}