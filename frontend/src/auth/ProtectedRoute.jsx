import { Navigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '@/lib/store'
import { RUTAS } from '@/constants/rutas'

export function ProtectedRoute({ children, roles, permiso }) {
  const { isAuthenticated, usuario, permisos } = useAuthStore()
  const location = useLocation()

  if (!isAuthenticated) {
    return <Navigate to={RUTAS.LOGIN} state={{ from: location }} replace />
  }

  if (roles && !roles.includes(usuario?.rol)) {
    return <Navigate to="/sin-acceso" replace />
  }

  if (permiso && !permisos?.[permiso]) {
    return <Navigate to="/sin-acceso" replace />
  }

  return children
}
