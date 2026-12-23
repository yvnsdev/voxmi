import { lazy, Suspense } from 'react'
import { createBrowserRouter, Navigate } from 'react-router-dom'
import { ProtectedRoute } from '@/auth/ProtectedRoute'
import { useAuthStore } from '@/lib/store'

const LoadingFullPage = () => (
  <div className="flex items-center justify-center min-h-screen bg-gray-50">
    <div className="flex flex-col items-center gap-3">
      <div className="w-8 h-8 bg-voxmi-700 rounded-lg animate-pulse" />
      <p className="text-sm text-gray-400">Cargando...</p>
    </div>
  </div>
)

const wrap = (element) => <Suspense fallback={<LoadingFullPage />}>{element}</Suspense>

// Lazy imports
const LoginPage = lazy(() => import('@/pages/auth/LoginPage'))
const OALLayout = lazy(() => import('@/layouts/OALLayout'))
const EmpresaLayout = lazy(() => import('@/layouts/EmpresaLayout'))
const OALDashboard = lazy(() => import('@/pages/oal/OALDash'))
const EmpresaDetalle = lazy(() => import('@/pages/oal/EmpresaDetalle'))
const EmpresaDashboard = lazy(() => import('@/pages/empresa/EmpresaDashboard'))
const CicloVigilancia = lazy(() => import('@/pages/empresa/CicloVigilancia'))
const ResultadosCEAL = lazy(() => import('@/pages/empresa/ResultadosCEAL'))
const MedidasIntervencion = lazy(() => import('@/pages/empresa/MedidasIntervencion'))
const Comite = lazy(() => import('@/pages/empresa/Comite'))
const CumplimientoEjecutivo = lazy(() => import('@/pages/empresa/CumplimientoEjecutivo'))
const DashboardComite = lazy(() => import('@/pages/empresa/DashboardComite'))
const MonitoreoInteligente = lazy(() => import('@/pages/empresa/MonitoreoInteligente'))
const RegistroCumplimiento = lazy(() => import('@/pages/empresa/RegistroCumplimiento'))
const ConfiguracionPage = lazy(() => import('@/pages/empresa/ConfiguracionPage'))
const SwarmPage = lazy(() => import('@/pages/empresa/SwarmPage'))
const ABMPage = lazy(() => import('@/pages/empresa/ABMPage'))
const AnaliticaCEAL = lazy(() => import('@/pages/empresa/AnaliticaCEAL'))
const MutualDashboard = lazy(() => import('@/pages/oal/MutualDashboard'));
const GestionOAL = lazy(() => import('@/pages/oal/GestionOAL'))
const TrabajadorPage = lazy(() => import('@/pages/micropulso/TrabajadorPage'))
const MicropulsoResponderPage = lazy(() => import('@/pages/micropulso/MicropulsoResponderPage'))

// ============================================================
// PLAN DE MEJORAMIENTO (SUSESO - Etapa 2)
// ============================================================
const PlanList = lazy(() => import('@/pages/plan/PlanList'))
const PlanForm = lazy(() => import('@/pages/plan/PlanForm'))
const PlanDetail = lazy(() => import('@/pages/plan/PlanDetail'))

function PostLoginRedirect() {
  const { contexto, esComite } = useAuthStore()
  if (!contexto) return <LoadingFullPage />
  if (contexto.tipo === 'oal') return <Navigate to="/oal/dashboard" replace />
  if (contexto.tipo === 'trabajador') return <Navigate to="/trabajador" replace />
  if (esComite()) return <Navigate to="/empresa/comite-panel" replace />
  return <Navigate to="/empresa/dashboard" replace />
}

function SinAccesoPage() {
  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="text-center">
        <h1 className="text-2xl font-medium text-gray-900">Sin acceso</h1>
        <p className="text-gray-500 mt-2">No tiene permisos para ver esta página.</p>
      </div>
    </div>
  )
}

export const router = createBrowserRouter([
  {
    path: '/',
    element: (
      <ProtectedRoute>
        <PostLoginRedirect />
      </ProtectedRoute>
    )
  },
  {
    path: '/login',
    element: wrap(<LoginPage />)
  },
  { path: '/trabajador', element: <ProtectedRoute roles={['trabajador']}>{wrap(<TrabajadorPage />)}</ProtectedRoute> },
  { path: '/micropulso/:token', element: wrap(<MicropulsoResponderPage />) },
  { path: '/encuesta/:token', element: wrap(<MicropulsoResponderPage />) },
  { path: '/micropulso/gracias', element: <div className="min-h-screen flex flex-col items-center justify-center gap-4"><h1 className="text-xl font-semibold">Gracias por responder</h1><p>Tu respuesta fue registrada.</p><a href="/" className="text-voxmi-700 underline">Volver a VoxMi</a></div> },
  {
    path: '/oal',
    element: (
      <ProtectedRoute roles={['super_admin_oal']}>
        {wrap(<OALLayout />)}
      </ProtectedRoute>
    ),
    children: [
      { index: true, element: <Navigate to="dashboard" replace /> },
      { path: 'dashboard', element: wrap(<OALDashboard />) },
      { path: 'mutual', element: wrap(<MutualDashboard />) },
      { path: 'empresas', element: wrap(<OALDashboard empresasView />) },
      { path: 'alertas', element: wrap(<GestionOAL seccion="alertas" />) },
      { path: 'recursos', element: wrap(<GestionOAL seccion="recursos" />) },
      { path: 'configuracion', element: wrap(<GestionOAL seccion="configuracion" />) },
      { path: 'empresa/:orgId', element: wrap(<EmpresaDetalle />) },
    ]
  },
  {
    path: '/empresa',
    element: (
      <ProtectedRoute roles={['admin_empresa', 'comite_aplicacion']}>
        {wrap(<EmpresaLayout />)}
      </ProtectedRoute>
    ),
    children: [
      { index: true, element: <Navigate to="dashboard" replace /> },
      { path: 'dashboard', element: wrap(<EmpresaDashboard />) },
      { path: 'analitica-ceal', element: wrap(<AnaliticaCEAL />) },
      { path: 'swarm', element: wrap(<SwarmPage />) },
      { path: 'ciclo', element: wrap(<CicloVigilancia />) },
      { path: 'ceal', element: wrap(<ResultadosCEAL />) },
      {
        path: 'medidas',
        element: (
          <ProtectedRoute permiso="puede_ver_medidas_detalle">
            {wrap(<MedidasIntervencion />)}
          </ProtectedRoute>
        )
      },
      // ============================================================
      // PLAN DE MEJORAMIENTO (SUSESO)
      // ============================================================
      {
        path: 'plan-mejoramiento',
        element: wrap(<PlanList />)
      },
      {
        path: 'plan-mejoramiento/nuevo',
        element: wrap(<PlanForm />)
      },
      {
        path: 'plan-mejoramiento/:id',
        element: wrap(<PlanDetail />)
      },
      {
        path: 'plan-mejoramiento/:id/editar',
        element: wrap(<PlanForm />)
      },
      { path: 'comite', element: wrap(<Comite />) },
      { path: 'cumplimiento', element: wrap(<CumplimientoEjecutivo />) },
      { path: 'comite-panel', element: wrap(<DashboardComite />) },
      {
        path: 'monitoreo',
        element: (
          <ProtectedRoute permiso="puede_ver_proyeccion">
            {wrap(<MonitoreoInteligente />)}
          </ProtectedRoute>
        )
      },
      { path: 'expediente', element: wrap(<RegistroCumplimiento />) },
      { path: 'configuracion', element: wrap(<ConfiguracionPage />) },
      { path: 'abm', element: wrap(<ABMPage />) },
    ]
  },
  { path: '/sin-acceso', element: wrap(<SinAccesoPage />) },
  { path: '*', element: <Navigate to="/" replace /> },
])
