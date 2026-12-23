import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore, useUIStore } from '@/lib/store'
import { RUTAS } from '@/constants/rutas'
import { authAPI } from '@/lib/api'
import { cn } from '@/lib/utils'
import { 
  Building2, 
  LogOut, 
  Menu, 
  ChevronLeft,
  LayoutDashboard,
  TrendingUp,
  AlertTriangle,
  ClipboardCheck,
  Users,
  Settings,
  BarChart3,
  ShieldCheck
} from 'lucide-react'
import { Button } from '@/components/ui/button'

// ============================================================
// NAVEGACIÓN - OAL CON MÓDULO MUTUAL
// ============================================================

const navItems = [
  { 
    href: RUTAS.OAL_DASHBOARD, 
    label: 'Dashboard General', 
    icono: LayoutDashboard 
  },
  { 
    href: '/oal/mutual', 
    label: 'Analítica Mutual', 
    icono: BarChart3,
    descripcion: 'Score cartera y ranking'
  },
  { 
    href: '/oal/empresas', 
    label: 'Empresas afiliadas', 
    icono: Building2 
  },
  { 
    href: '/oal/alertas', 
    label: 'Alertas Regulatorias', 
    icono: AlertTriangle 
  },
  { 
    href: '/oal/recursos', 
    label: 'Asignación de Recursos', 
    icono: ClipboardCheck 
  },
  { 
    href: '/oal/configuracion', 
    label: 'Configuración', 
    icono: Settings 
  },
]

// ============================================================
// NAVEGACIÓN SECUNDARIA - MÓDULO MUTUAL
// ============================================================

const mutualItems = [
  { 
    href: '/oal/mutual', 
    label: 'Score de Cartera', 
    icono: TrendingUp,
    nivel: 'Gerente General'
  },
  { 
    href: '/oal/mutual/ranking', 
    label: 'Ranking de Empresas', 
    icono: ShieldCheck,
    nivel: 'Gerente / Jefe'
  },
  { 
    href: '/oal/mutual/cc', 
    label: 'Centros de Costo', 
    icono: Users,
    nivel: 'Prevencionista'
  },
]

export default function OALLayout() {
  const { usuario, resumenPortfolio, logout } = useAuthStore()
  const { sidebarAbierto, toggleSidebar } = useUIStore()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try { await authAPI.logout() } catch {}
    logout()
    navigate(RUTAS.LOGIN)
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* ============================================================
      SIDEBAR
      ============================================================ */}
      <aside className={cn(
        'flex flex-col bg-white border-r border-gray-200 transition-all duration-200',
        sidebarAbierto ? 'w-64' : 'w-16'
      )}>
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-gray-100">
          {sidebarAbierto && (
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 bg-voxmi-700 rounded-lg flex items-center justify-center">
                <span className="text-white text-xs font-bold">V</span>
              </div>
              <span className="font-semibold text-gray-900 text-sm">VoxMi OAL</span>
            </div>
          )}
          <Button variant="ghost" size="icon" onClick={toggleSidebar} className="h-8 w-8">
            {sidebarAbierto ? <ChevronLeft size={16} /> : <Menu size={16} />}
          </Button>
        </div>

        {/* Alertas */}
        {sidebarAbierto && resumenPortfolio?.hitos_vencidos_total > 0 && (
          <div className="mx-3 mt-3 px-3 py-2 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-xs text-red-700 font-medium">
              {resumenPortfolio.hitos_vencidos_total} plazos vencidos en el portfolio
            </p>
          </div>
        )}

        {/* Navegación principal */}
        <nav className="flex-1 p-3 space-y-0.5 mt-2 overflow-y-auto">
          {navItems.map((item) => (
            <NavLink
              key={item.href}
              to={item.href}
              className={({ isActive }) => cn(
                'flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors',
                isActive
                  ? 'bg-voxmi-50 text-voxmi-700 font-medium'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              )}
            >
              <item.icono size={18} className="flex-shrink-0" />
              {sidebarAbierto && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="p-3 border-t border-gray-100">
          {sidebarAbierto && (
            <p className="text-xs text-gray-400 px-3 mb-2 truncate">{usuario?.email}</p>
          )}
          <button
            onClick={handleLogout}
            className="flex items-center gap-3 px-3 py-2 w-full rounded-lg text-sm text-gray-500 hover:bg-gray-100 transition-colors"
          >
            <LogOut size={16} className="flex-shrink-0" />
            {sidebarAbierto && <span>Cerrar sesión</span>}
          </button>
        </div>
      </aside>

      {/* ============================================================
      CONTENIDO PRINCIPAL
      ============================================================ */}
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}