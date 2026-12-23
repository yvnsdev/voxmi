import { useQuery } from '@tanstack/react-query'
import { Link, useNavigate } from 'react-router-dom'
import { authAPI, micropulsosAPI } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { Button } from '@/components/ui/button'

export default function TrabajadorPage() {
  const { usuario, logout } = useAuthStore()
  const navigate = useNavigate()
  const { data: encuestas = [], isLoading, error, refetch } = useQuery({
    queryKey: ['mis-encuestas', usuario?.id],
    queryFn: async () => {
      const { data } = await micropulsosAPI.misEncuestas()
      if (!data.success) throw new Error(data.error?.message || 'No se pudieron cargar las encuestas')
      return data.data
    },
  })

  const cerrarSesion = async () => {
    try { await authAPI.logout() } finally { logout(); navigate('/login') }
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <header className="bg-white border-b px-6 py-4 flex items-center justify-between gap-4">
        <span className="font-semibold text-voxmi-700">VoxMi</span>
        <Button variant="outline" onClick={cerrarSesion}>Cerrar sesión</Button>
      </header>
      <section className="max-w-3xl mx-auto p-6 space-y-5">
        <h1 className="text-2xl font-semibold">Mis encuestas</h1>
        <p className="text-sm text-gray-600">{usuario?.nombre}</p>
        {isLoading && <p>Cargando encuestas...</p>}
        {error && <div className="rounded-lg border border-red-200 bg-red-50 p-4"><p>{error.message}</p><Button variant="outline" onClick={() => refetch()}>Reintentar</Button></div>}
        {!isLoading && !error && !encuestas.length && <p className="bg-white rounded-lg border p-6">Aún no tienes micropulsos asignados.</p>}
        {encuestas.map((encuesta, index) => (
          <div key={`${encuesta.año}-${encuesta.mes}-${index}`} className="bg-white border rounded-lg p-5 flex items-center justify-between gap-4">
            <div>
              <h2 className="font-medium">Micropulso {encuesta.mes}/{encuesta.año}</h2>
              <p className="text-sm text-gray-500 capitalize">{encuesta.estado}</p>
              {encuesta.token && <p className="text-xs text-gray-500">Disponible hasta {encuesta.fecha_vencimiento.slice(0, 10)}</p>}
            </div>
            {encuesta.token && <Link to={`/micropulso/${encuesta.token}`} className="bg-voxmi-700 text-white rounded px-4 py-2 text-sm">Responder</Link>}
          </div>
        ))}
      </section>
    </main>
  )
}
