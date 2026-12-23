import { createContext, useContext, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useAuthStore } from '@/lib/store'
import { authAPI } from '@/lib/api'
import { QK } from '@/constants/queryKeys'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const { accessToken, setConfig, logout, isAuthenticated } = useAuthStore()

  const { isLoading } = useQuery({
    queryKey: QK.ME_CONFIG,
    queryFn: async () => {
      const response = await authAPI.meConfig()
      const config = response.data.data
      setConfig(config)
      return config
    },
    enabled: !!accessToken && !isAuthenticated,
    retry: false,
    onError: () => logout()
  })

  return (
    <AuthContext.Provider value={{ isLoading }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuthContext = () => useContext(AuthContext)