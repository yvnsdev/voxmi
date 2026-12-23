import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { monitoreoAPI } from '@/lib/api'
import { QK } from '@/constants/queryKeys'

// Sección 3 — Proyección
export function useProyeccionRiesgo(orgId) {
  return useQuery({
    queryKey: QK.PROYECCION(orgId),
    queryFn: async () => {
      const res = await monitoreoAPI.getProyeccionRiesgo(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 15 * 60 * 1000,
    refetchInterval: 15 * 60 * 1000,
    retry: false,
  })
}

// Sección 3 — Evolución 24 meses
export function useEvolucion24M(orgId) {
  return useQuery({
    queryKey: QK.EVOLUCION_24M(orgId),
    queryFn: async () => {
      const res = await monitoreoAPI.evolucion24m(orgId)
      // El endpoint devuelve { success: true, data: { ... } }
      const data = res.data.data
      
      // Devolver la estructura completa que espera el componente
      return {
        ...data,  // Mantener la estructura original (sin_medidas, con_medidas, etc.)
        evolucion: data?.sin_medidas?.evolucion || data?.evolucion || [],
        disponible: data?.disponible || false,
        simulacion_id: data?.sin_medidas?.simulacion_id || data?.simulacion_id || null,
        sin_medidas: data?.sin_medidas || { evolucion: [] },
        con_medidas: data?.con_medidas || null,
        centros: data?.centros || [],
        eventos: data?.eventos || []
      }
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })
}

// Sección 4 — Encuestas de seguimiento
export function useResultadosEncuesta(orgId) {
  return useQuery({
    queryKey: QK.ENCUESTA_RESULTADOS(orgId),
    queryFn: async () => {
      const res = await monitoreoAPI.resultadosEncuesta(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })
}

// Sección 3/4 — Ejecutar simulación (24 meses)
export function useEjecutarSimulacion(orgId) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => monitoreoAPI.ejecutarSimulacion(orgId, { meses: 24 }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QK.PROYECCION(orgId) })
      queryClient.invalidateQueries({ queryKey: QK.EVOLUCION_24M(orgId) })
    }
  })
}

// Sección 2 — Diagnóstico por unidad
export function useDiagnosticoUnidades(orgId) {
  return useQuery({
    queryKey: QK.DIAGNOSTICO_UNIDADES(orgId),
    queryFn: async () => {
      const res = await monitoreoAPI.diagnosticoUnidades(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 10 * 60 * 1000,
  })
}

// Sección 4 — Timeline medidas + encuestas
export function useTimeline(orgId) {
  return useQuery({
    queryKey: QK.TIMELINE(orgId),
    queryFn: async () => {
      const res = await monitoreoAPI.timeline(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })
}

// Sección 5 — Trazabilidad
export function useTrazabilidad(orgId) {
  return useQuery({
    queryKey: QK.TRAZABILIDAD(orgId),
    queryFn: async () => {
      const res = await monitoreoAPI.trazabilidad(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 10 * 60 * 1000,
  })
}

// Sección 6 - Simulación contrafáctica
export function useProyeccionContrafactica() {
  const [isLoading, setIsLoading] = useState(false)
  const [proyeccion, setProyeccion] = useState(null)
  
  const ejecutarSimulacion = async (orgId, factores, centroId = null) => {
    if (!orgId) return
    
    setIsLoading(true)
    try {
      const res = await monitoreoAPI.proyeccionContrafactica(orgId, factores, centroId)
      if (res.data.success) {
        setProyeccion(res.data.data)
      } else {
        console.error('Error al obtener proyección contrafáctica:', res.data.error?.message || 'Error desconocido')
        setProyeccion(null)
      }
    } catch (error) {
      console.error('Error en simulación contrafáctica:', error)
      setProyeccion(null)
    } finally {
      setIsLoading(false)
    }
  }
  
  return { proyeccion, isLoading, ejecutarSimulacion }
}