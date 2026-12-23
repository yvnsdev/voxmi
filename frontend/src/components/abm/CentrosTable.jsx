// frontend/src/components/abm/CentrosTable.jsx
import { useState, useEffect } from 'react'
import { useAuthStore } from '@/lib/store'
import { centrosCostoAPI } from '@/lib/api'

export default function CentrosTable({ onEdit, onRefresh }) {
  const [centros, setCentros] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const orgId = useAuthStore((s) => s.getOrgId())

  const cargarCentros = async () => {
    if (!orgId) return
    setLoading(true)
    try {
      const res = await centrosCostoAPI.listar(orgId)
      setCentros(res.data.items || [])
      setError(null)
    } catch (err) {
      setError('Error al cargar centros de costo')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    cargarCentros()
  }, [orgId, onRefresh])

  const handleEliminar = async (id, nombre) => {
    if (!confirm(`¿Eliminar centro "${nombre}"?`)) return
    try {
      await centrosCostoAPI.eliminar(id)
      cargarCentros()
    } catch (err) {
      alert('Error al eliminar (puede tener trabajadores asociados)')
    }
  }

  if (loading) return <div className="text-center py-4">Cargando centros...</div>
  if (error) return <div className="text-red-500 text-center py-4">{error}</div>

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Nombre</th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Carga Base</th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Dotación</th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Perfil</th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Acciones</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {centros.map((centro) => (
            <tr key={centro.id} className="hover:bg-gray-50">
              <td className="px-4 py-3 text-sm text-gray-900">{centro.nombre}</td>
              <td className="px-4 py-3 text-sm text-gray-600">{centro.carga_base}</td>
              <td className="px-4 py-3 text-sm text-gray-600">{centro.dotacion}</td>
              <td className="px-4 py-3 text-sm text-gray-600">{centro.perfil_puesto || 'oficina'}</td>
              <td className="px-4 py-3 text-right space-x-2">
                <button
                  onClick={() => onEdit(centro)}
                  className="text-blue-600 hover:text-blue-800 text-sm"
                >
                  Editar
                </button>
                <button
                  onClick={() => handleEliminar(centro.id, centro.nombre)}
                  className="text-red-600 hover:text-red-800 text-sm"
                >
                  Eliminar
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {centros.length === 0 && (
        <div className="text-center py-8 text-gray-500">No hay centros de costo registrados</div>
      )}
    </div>
  )
}