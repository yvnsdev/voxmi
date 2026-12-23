import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'

export function useCicloVigilancia(orgId) {
  return useQuery({
    queryKey: ['ciclo', orgId],
    queryFn: async () => {
      const res = await api.get(`/gestion/ciclo/estado/${orgId}`)
      return res.data.data
    },
    enabled: !!orgId,
  })
}

export function useResultadosCEAL(orgId) {
  return useQuery({
    queryKey: ['ceal', orgId],
    queryFn: async () => {
      const res = await api.get(`/ceal-sm/resultados/${orgId}`)
      console.log('[useResultadosCEAL] API Response:', res.data)
      return res.data.data
    },
    enabled: !!orgId,
  })
}