// frontend/src/pages/empresa/ABMPage.jsx
import { useState } from 'react'
import { TopBar } from '@/components/shared/TopBar'
import CentrosTable from '@/components/abm/CentrosTable'
import CentroForm from '@/components/abm/CentroForm'

export default function ABMPage() {
  const [showForm, setShowForm] = useState(false)
  const [editingCentro, setEditingCentro] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)

  const handleEdit = (centro) => {
    setEditingCentro(centro)
    setShowForm(true)
  }

  const handleSave = () => {
    setShowForm(false)
    setEditingCentro(null)
    setRefreshKey(prev => prev + 1)
  }

  const handleCancel = () => {
    setShowForm(false)
    setEditingCentro(null)
  }

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Gestión de Centros de Costo"
        subtitulo="Administrar unidades de análisis de la organización"
      />

      <div className="flex-1 overflow-auto p-6">
        <div className="mb-4 flex justify-between items-center">
          <h2 className="text-lg font-semibold text-gray-900">Centros de Costo</h2>
          {!showForm && (
            <button
              onClick={() => setShowForm(true)}
              className="px-4 py-2 bg-cyan-600 text-white rounded-md hover:bg-cyan-700"
            >
              + Nuevo Centro
            </button>
          )}
        </div>

        {showForm ? (
          <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
            <h3 className="text-md font-semibold mb-4">
              {editingCentro ? 'Editar Centro' : 'Nuevo Centro'}
            </h3>
            <CentroForm
              centro={editingCentro}
              onSave={handleSave}
              onCancel={handleCancel}
            />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <CentrosTable
              key={refreshKey}
              onEdit={handleEdit}
              onRefresh={refreshKey}
            />
          </div>
        )}
      </div>
    </div>
  )
}