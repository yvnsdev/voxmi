import { useQuery } from '@tanstack/react-query'
import { cumplimientoAPI } from '@/lib/api'
import { QK } from '@/constants/queryKeys'

export function useExpediente(orgId, params = {}) {
  return useQuery({
    queryKey: [...QK.EXPEDIENTE(orgId), params],
    queryFn: async () => {
      const res = await cumplimientoAPI.expediente(orgId, params)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })
}