import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore, useUIStore } from '@/lib/store'
import { RUTAS } from '@/constants/rutas'
import { authAPI } from '@/lib/api'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard, GitBranch, ClipboardList, CheckSquare,
  Users, ShieldCheck, Activity, FileText, LogOut,
  Menu, ChevronLeft, AlertCircle, Settings, BarChart3,
  FileSpreadsheet  // <-- AGREGADO PARA PLAN DE MEJORAMIENTO
} from 'lucide-react'
import { Button } from '@/components/ui/button'

// ============================================================
// SECCIÓN 1: Cumplimiento normativo
// ============================================================
const navNormativo = [
  { href: RUTAS.EMPRESA_DASHBOARD,    label: 'Inicio',           icono: LayoutDashboard },
  { href: RUTAS.EMPRESA_CICLO,        label: 'Proceso de vigilancia', icono: GitBranch },
  { href: RUTAS.EMPRESA_CEAL,         label: 'Diagnóstico CEAL-SM',   icono: ClipboardList },
  { href: RUTAS.EMPRESA_MEDIDAS,      label: 'Medidas',          icono: CheckSquare,
    permiso: 'puede_ver_medidas_detalle' },
  // ============================================================
  // PLAN DE MEJORAMIENTO (SUSESO - Etapa 2)
  // ============================================================
  { href: '/empresa/plan-mejoramiento', label: 'Plan de Mejoramiento', icono: FileSpreadsheet },
  { href: RUTAS.EMPRESA_COMITE,       label: 'Comité',           icono: Users },
  { href: RUTAS.EMPRESA_CUMPLIMIENTO, label: 'Estado de cumplimiento', icono: ShieldCheck },
  { href: '/empresa/configuracion', label: 'Configuración', icono: Settings },
]

// ============================================================
// SECCIÓN 2: Analítica y monitoreo
// ============================================================
const navAnalitica = [
  { href: '/empresa/analitica-ceal', label: 'Analítica CEAL-SM', icono: BarChart3,
    permiso: 'puede_ver_proyeccion' },
  { href: '/empresa/monitoreo',   label: 'Dashboard de monitoreo', icono: Activity,
    permiso: 'puede_ver_proyeccion' },
  { href: RUTAS.EMPRESA_EXPEDIENTE,  label: 'Registro de cumplimiento', icono: FileText },
]

export default function EmpresaLayout() {
  const { usuario, permisos, perfilEmpresa, esComite, logout } = useAuthStore()
  const { sidebarAbierto, toggleSidebar } = useUIStore()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try { await authAPI.logout() } catch {}
    logout()
    navigate(RUTAS.LOGIN)
  }

  // El comité tiene navegación simplificada
  if (esComite()) {
    return <EmpresaLayoutComite onLogout={handleLogout} />
  }

  const filtrarPorPermiso = (items) =>
    items.filter(item => !item.permiso || permisos?.[item.permiso])

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className={cn(
        'flex flex-col bg-white border-r border-gray-200 transition-all duration-200',
        sidebarAbierto ? 'w-64' : 'w-16'
      )}>
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-gray-100">
          {sidebarAbierto && (
            <div>
              <div className="flex items-center gap-2 mb-0.5">
                <div className="w-7 h-7 bg-voxmi-700 rounded-lg flex items-center justify-center">
                  <span className="text-white text-xs font-bold">V</span>
                </div>
                <span className="font-semibold text-gray-900 text-sm">VoxMi</span>
              </div>
              {perfilEmpresa && (
                <span className={cn(
                  'text-xs px-2 py-0.5 rounded-full ml-9',
                  'bg-gray-100 text-gray-600'
                )}>
                  {perfilEmpresa.label}
                </span>
              )}
            </div>
          )}
          <Button variant="ghost" size="icon" onClick={toggleSidebar} className="h-8 w-8">
            {sidebarAbierto ? <ChevronLeft size={16} /> : <Menu size={16} />}
          </Button>
        </div>

        {/* Alerta de perfil D */}
        {sidebarAbierto && perfilEmpresa?.perfil === 'D' && (
          <div className="mx-3 mt-3 px-3 py-2 bg-amber-50 border border-amber-200 rounded-lg">
            <div className="flex items-start gap-2">
              <AlertCircle size={14} className="text-amber-600 flex-shrink-0 mt-0.5" />
              <p className="text-xs text-amber-700">
                {perfilEmpresa.primer_paso}
              </p>
            </div>
          </div>
        )}

        {/* Navegación */}
        <nav className="flex-1 p-3 overflow-y-auto">
          {/* Sección 1 — Cumplimiento normativo */}
          {sidebarAbierto && (
            <p className="text-xs font-medium text-gray-400 uppercase tracking-wide px-3 mb-2 mt-2">
              Cumplimiento normativo
            </p>
          )}
          <div className="space-y-0.5">
            {filtrarPorPermiso(navNormativo).map((item) => (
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
                <item.icono size={17} className="flex-shrink-0" />
                {sidebarAbierto && <span>{item.label}</span>}
              </NavLink>
            ))}
          </div>

          {/* Separador visual entre secciones */}
          <div className="my-3 border-t border-gray-100" />

          {/* Sección 2 — Analítica y monitoreo */}
          {sidebarAbierto && (
            <p className="text-xs font-medium text-gray-400 uppercase tracking-wide px-3 mb-2">
              Analítica y monitoreo
            </p>
          )}
          <div className="space-y-0.5">
            {filtrarPorPermiso(navAnalitica).map((item) => (
              <NavLink
                key={item.href}
                to={item.href}
                className={({ isActive }) => cn(
                  'flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors',
                  isActive
                    ? 'bg-cyan-50 text-cyan-700 font-medium'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                )}
              >
                <item.icono size={17} className="flex-shrink-0" />
                {sidebarAbierto && <span>{item.label}</span>}
              </NavLink>
            ))}
          </div>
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

      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}

// ============================================================
// LAYOUT SIMPLIFICADO PARA EL COMITÉ PARITARIO
// ============================================================
function EmpresaLayoutComite({ onLogout }) {
  const { sidebarAbierto, toggleSidebar } = useUIStore()
  const { usuario } = useAuthStore()

  const navComite = [
    { href: '/empresa/comite-panel', label: 'Panel del comité',  icono: LayoutDashboard },
    { href: '/empresa/expediente',   label: 'Cumplimiento',      icono: ShieldCheck },
  ]

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className={cn(
        'flex flex-col bg-white border-r border-gray-200 transition-all duration-200',
        sidebarAbierto ? 'w-60' : 'w-16'
      )}>
        <div className="flex items-center justify-between p-4 border-b border-gray-100">
          {sidebarAbierto && (
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 bg-voxmi-700 rounded-lg flex items-center justify-center">
                <span className="text-white text-xs font-bold">V</span>
              </div>
              <span className="font-semibold text-gray-900 text-sm">VoxMi Comité</span>
            </div>
          )}
          <Button variant="ghost" size="icon" onClick={toggleSidebar} className="h-8 w-8">
            {sidebarAbierto ? <ChevronLeft size={16} /> : <Menu size={16} />}
          </Button>
        </div>
        <nav className="flex-1 p-3 space-y-0.5 mt-2">
          {navComite.map((item) => (
            <NavLink
              key={item.href}
              to={item.href}
              className={({ isActive }) => cn(
                'flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors',
                isActive ? 'bg-voxmi-50 text-voxmi-700 font-medium'
                         : 'text-gray-600 hover:bg-gray-100'
              )}
            >
              <item.icono size={17} className="flex-shrink-0" />
              {sidebarAbierto && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>
        <div className="p-3 border-t border-gray-100">
          {sidebarAbierto && (
            <p className="text-xs text-gray-400 px-3 mb-2 truncate">{usuario?.email}</p>
          )}
          <button onClick={onLogout}
            className="flex items-center gap-3 px-3 py-2 w-full rounded-lg text-sm text-gray-500 hover:bg-gray-100">
            <LogOut size={16} className="flex-shrink-0" />
            {sidebarAbierto && <span>Cerrar sesión</span>}
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto"><Outlet /></main>
    </div>
  )
}