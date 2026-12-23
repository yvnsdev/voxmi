// frontend/src/components/oal/PrescribirModal.jsx

import { useState } from 'react'
import api from '@/lib/api'
import { X } from 'lucide-react'

const TIPOS_ACCION = [
  { id: 'aplicar_ceal', nombre: 'Aplicar CEAL-SM', plazo_sugerido: 30 },
  { id: 'conformar_comite', nombre: 'Constituir Comité de Aplicación', plazo_sugerido: 15 },
  { id: 'medida_correctiva', nombre: 'Implementar medida correctiva', plazo_sugerido: 90 },
  { id: 'capacitacion', nombre: 'Capacitación en liderazgo', plazo_sugerido: 60 },
  { id: 'reunion_seguimiento', nombre: 'Reunión de seguimiento', plazo_sugerido: 30 },
]

export function PrescribirModal({ isOpen, onClose, empresaId, empresaNombre, onSuccess }) {
  const [tipo, setTipo] = useState('medida_correctiva')
  const [fechaLimite, setFechaLimite] = useState('')
  const [responsable, setResponsable] = useState('')
  const [nota, setNota] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  if (!isOpen) return null

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    setError(null)

    try {
      const payload = {
        dimension: tipo === 'aplicar_ceal' ? 'CEAL' : 
                   tipo === 'conformar_comite' ? 'COMITE' :
                   tipo === 'capacitacion' ? 'QL' :
                   tipo === 'reunion_seguimiento' ? 'GESTION' : 'CT',
        descripcion: `${TIPOS_ACCION.find(t => t.id === tipo)?.nombre}${nota ? `: ${nota}` : ''}`,
        fecha_prescripcion: new Date().toISOString().split('T')[0],
        fecha_verificacion_corto: fechaLimite,
        responsable_nombre: responsable,
        estado: 'propuesta',
        origen: 'oal'
      }

      await api.post('/gestion/medidas/prescribir', payload)
      
      if (onSuccess) onSuccess()
      onClose()
    } catch (err) {
      console.error('Error al prescribir:', err)
      setError('No se pudo prescribir la acción. Intente nuevamente.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md mx-4">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Prescribir acción</h2>
          <button
            onClick={onClose}
            className="p-1 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X size={20} className="text-gray-500" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
              {error}
            </div>
          )}

          {/* Empresa */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Empresa
            </label>
            <input
              type="text"
              value={empresaNombre || ''}
              disabled
              className="w-full px-3 py-2 border border-gray-300 rounded-lg bg-gray-50 text-gray-500"
            />
          </div>

          {/* Tipo de acción */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Tipo de acción *
            </label>
            <select
              value={tipo}
              onChange={(e) => setTipo(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              required
            >
              {TIPOS_ACCION.map(t => (
                <option key={t.id} value={t.id}>{t.nombre}</option>
              ))}
            </select>
          </div>

          {/* Fecha límite */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Fecha límite *
            </label>
            <input
              type="date"
              value={fechaLimite}
              onChange={(e) => setFechaLimite(e.target.value)}
              min={new Date().toISOString().split('T')[0]}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              required
            />
            <p className="text-xs text-gray-400 mt-1">
              Plazo sugerido: {TIPOS_ACCION.find(t => t.id === tipo)?.plazo_sugerido} días
            </p>
          </div>

          {/* Responsable */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Responsable en la empresa
            </label>
            <input
              type="text"
              value={responsable}
              onChange={(e) => setResponsable(e.target.value)}
              placeholder="Nombre y cargo del responsable"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Nota adicional */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Nota adicional
            </label>
            <textarea
              value={nota}
              onChange={(e) => setNota(e.target.value)}
              rows={3}
              placeholder="Instrucciones o comentarios adicionales..."
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Botones */}
          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              {submitting ? 'Prescribiendo...' : 'Prescribir'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}