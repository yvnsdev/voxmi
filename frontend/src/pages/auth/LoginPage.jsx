import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/lib/store'
import { authAPI } from '@/lib/api'

export default function LoginPage() {
  const [email, setEmail] = useState('oal@voxmi.cl')
  const [password, setPassword] = useState('oal123')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { setTokens, setConfig } = useAuthStore()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    
    try {
      const loginRes = await authAPI.login(email, password)
      const loginData = loginRes?.data?.data ?? loginRes?.data
      if (!loginData?.access_token || !loginData?.refresh_token) {
        throw new Error(loginRes?.data?.error?.message || 'Credenciales inválidas')
      }

      const { access_token, refresh_token, expires_in } = loginData
      setTokens(access_token, refresh_token, expires_in)
      
      const configRes = await authAPI.meConfig()
      const configData = configRes?.data?.data ?? configRes?.data
      if (!configData) {
        throw new Error('No se pudo cargar la configuración del usuario')
      }
      setConfig(configData)
      
      navigate('/')
    } catch (err) {
      setError(err.message || 'Error al iniciar sesión')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white p-6 rounded shadow-md w-96">
        <h1 className="text-2xl font-bold text-center mb-4">VoxMi</h1>
        
        {error && (
          <div className="bg-red-100 text-red-700 p-2 rounded mb-4 text-sm">
            {error}
          </div>
        )}
        
        <form onSubmit={handleSubmit}>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full p-2 border rounded mb-3"
            placeholder="Correo electrónico"
            required
          />
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full p-2 border rounded mb-4"
            placeholder="Contraseña"
            required
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-voxmi-700 text-white py-2 rounded hover:bg-voxmi-600 disabled:opacity-50"
          >
            {loading ? 'Ingresando...' : 'Ingresar'}
          </button>
        </form>
        
        <p className="text-center text-xs text-gray-400 mt-4">
          Protocolo MINSAL 2022 · Manual SUSESO · Ley 21.643
        </p>
      </div>
    </div>
  )
}