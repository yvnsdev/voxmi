import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { useAuthStore } from '@/lib/store'

export function useOALPortfolio() {
  const oalId = useAuthStore((s) => s.getOALId())

  return useQuery({
    queryKey: ['oal', oalId, 'portfolio'],
    queryFn: async () => {
      const res = await api.get('/reportes/oal/consolidado')
      return res.data.data
    },
    enabled: !!oalId,
  })
}

export function useOALAlertas() {
  const oalId = useAuthStore((s) => s.getOALId())

  return useQuery({
    queryKey: ['oal', oalId, 'alertas'],
    queryFn: async () => {
      const res = await api.get('/reportes/oal/alertas')
      return res.data.data
    },
    enabled: !!oalId,
  })
}