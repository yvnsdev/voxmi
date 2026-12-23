// frontend/src/components/abm/CentroForm.jsx
import { useState } from 'react'
import { useAuthStore } from '@/lib/store'
import { centrosCostoAPI } from '@/lib/api'

export default function CentroForm({ centro, onSave, onCancel }) {
  const [formData, setFormData] = useState({
    nombre: centro?.nombre || '',
    carga_base: centro?.carga_base || 0.5,
    dotacion: centro?.dotacion || 0,
    perfil_puesto: centro?.perfil_puesto || 'oficina',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const orgId = useAuthStore((s) => s.getOrgId())

  const perfiles = ['oficina', 'terreno', 'callcenter', 'bodega']

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      if (centro?.id) {
        await centrosCostoAPI.actualizar(centro.id, formData)
      } else {
        await centrosCostoAPI.crear({
          organizacion_id: orgId,
          ...formData
        })
      }
      onSave()
    } catch (err) {
      setError('Error al guardar el centro')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Nombre</label>
        <input
          type="text"
          required
          value={formData.nombre}
          onChange={(e) => setFormData({ ...formData, nombre: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-cyan-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Carga Base (0-1)</label>
        <input
          type="number"
          step="0.05"
          min="0"
          max="1"
          required
          value={formData.carga_base}
          onChange={(e) => setFormData({ ...formData, carga_base: parseFloat(e.target.value) })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-cyan-500"
        />
        <p className="text-xs text-gray-500 mt-1">0.45=bajo, 0.65=medio, 0.75=alto, 0.85=crítico</p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Dotación</label>
        <input
          type="number"
          min="0"
          required
          value={formData.dotacion}
          onChange={(e) => setFormData({ ...formData, dotacion: parseInt(e.target.value) })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-cyan-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Perfil de Puesto</label>
        <select
          value={formData.perfil_puesto}
          onChange={(e) => setFormData({ ...formData, perfil_puesto: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-cyan-500"
        >
          {perfiles.map(p => (
            <option key={p} value={p}>{p}</option>
          ))}
        </select>
      </div>

      {error && <div className="text-red-500 text-sm">{error}</div>}

      <div className="flex justify-end gap-2 pt-2">
        <button
          type="button"
          onClick={onCancel}
          className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={loading}
          className="px-4 py-2 bg-cyan-600 text-white rounded-md hover:bg-cyan-700 disabled:opacity-50"
        >
          {loading ? 'Guardando...' : centro ? 'Actualizar' : 'Crear'}
        </button>
      </div>
    </form>
  )
}