import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { AlertasPortfolio } from '@/components/oal/AlertasPortfolio'
import { EmptyState } from '@/components/shared/EmptyState'
import { Button } from '@/components/ui/button'

const endpoints = {
  alertas: '/reportes/oal/alertas',
  recursos: '/api/mutual/asignacion/recursos',
}

const titulos = {
  alertas: 'Alertas regulatorias',
  recursos: 'Asignación de recursos',
  configuracion: 'Configuración',
}

export default function GestionOAL({ seccion }) {
  const { usuario, contexto } = useAuthStore()
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['oal', contexto?.oal_id, seccion],
    enabled: Boolean(endpoints[seccion]),
    queryFn: async () => {
      const response = await api.get(endpoints[seccion])
      if (!response.data.success) throw new Error(response.data.error?.message || 'No se pudieron cargar los datos')
      return response.data.data
    },
  })

  return (
    <div className="p-6 space-y-5">
      <h1 className="text-xl font-semibold">{titulos[seccion]}</h1>
      {isLoading && <p className="text-sm text-gray-500">Cargando...</p>}
      {error && <div className="bg-red-50 border rounded-lg p-4"><p className="text-red-700 mb-3">{error.message}</p><Button variant="outline" onClick={() => refetch()}>Reintentar</Button></div>}
      {seccion === 'alertas' && data && <AlertasPortfolio alertas={Array.isArray(data) ? data : data.alertas || []} />}
      {seccion === 'recursos' && data && (
        data.total_empresas === 0 ? <EmptyState titulo="Sin empresas para evaluar" descripcion="Los recursos se priorizan a partir del riesgo de las empresas registradas." /> :
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              {[
                ['Visitas prioritarias', data.visitas_prioritarias],
                ['Visitas regulares', data.visitas_regulares],
                ['Monitoreo remoto', data.monitoreo_remoto],
              ].map(([label, value]) => <div key={label} className="bg-white rounded-xl border p-4"><p className="text-sm text-gray-500">{label}</p><p className="text-2xl font-semibold">{value}</p></div>)}
            </div>
            <p className="bg-white border rounded-lg p-4">{data.recomendacion}</p>
          </div>
      )}
      {seccion === 'configuracion' && <div className="bg-white border rounded-xl p-5 space-y-4"><h2 className="font-medium">Cuenta y organización</h2><dl className="text-sm space-y-2"><dt>Nombre</dt><dd className="font-medium">{usuario?.nombre}</dd><dt>Correo</dt><dd className="font-medium">{usuario?.email}</dd><dt>Rol</dt><dd className="font-medium">Administrador OAL</dd></dl><Link className="text-voxmi-700 underline text-sm" to="/oal/empresas">Administrar empresas afiliadas</Link></div>}
    </div>
  )
}
