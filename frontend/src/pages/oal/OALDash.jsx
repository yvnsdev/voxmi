// frontend/src/pages/oal/OALDash.jsx

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/lib/store'
import api from '@/lib/api'
import { TendenciaBadge } from '@/components/oal/TendenciaBadge'
import { PrioridadBadge } from '@/components/oal/PrioridadBadge'
import { PrescribirModal } from '@/components/oal/PrescribirModal'
import { cn } from '@/lib/utils'

export default function OALDash() {
  const navigate = useNavigate()
  const [empresas, setEmpresas] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [modalPrescribir, setModalPrescribir] = useState({ isOpen: false, empresaId: null, empresaNombre: '' })

  // Prioridades manuales para demo
  const prioridadesDemo = {
    'aadc8505-fa4a-4749-aa9a-4406817cb670': 'ALTA',   // Empresa A
    '0cc27751-4678-4a20-a708-26805978c6bb': 'MEDIA',  // Empresa B
    '31661ac5-48f2-4672-a38c-3229e4fc8a9d': 'BAJA',   // Empresa C
    'bfe7e03e-0092-4d31-abcd-bfe69ad8f947': 'ALTA',   // Empresa D
    'f38c2952-b6cb-4de9-8202-525014414a76': 'ALTA',   // Empresa E (sin CEAL)
  }

  useEffect(() => {
    cargarEmpresas()
  }, [])

  const cargarEmpresas = async () => {
    try {
      const response = await api.get('/organizaciones/')
      setEmpresas(response.data.data)
    } catch (err) {
      console.error('Error cargando empresas:', err)
      setError('No se pudieron cargar las empresas')
    } finally {
      setLoading(false)
    }
  }

  const getEstadoRiesgoColor = (estado) => {
    const colores = {
      'R4_NORMATIVO': 'text-red-600 bg-red-50',
      'R4_NORMATIVO_CRITICO': 'text-red-700 bg-red-100',
      'R3_SEDIMENTANDO': 'text-orange-600 bg-orange-50',
      'R2_INICIPIENTE': 'text-yellow-600 bg-yellow-50',
      'R1_NORMAL': 'text-green-600 bg-green-50',
      'R5_RECUPERACION': 'text-blue-600 bg-blue-50',
    }
    return colores[estado] || 'text-gray-600 bg-gray-50'
  }

  const getEstadoRiesgoTexto = (estado) => {
    const textos = {
      'R4_NORMATIVO': 'Crítico',
      'R4_NORMATIVO_CRITICO': 'Crítico urgente',
      'R3_SEDIMENTANDO': 'Activo',
      'R2_INICIPIENTE': 'Alerta',
      'R1_NORMAL': 'Sin riesgo',
      'R5_RECUPERACION': 'Recuperación',
    }
    return textos[estado] || estado
  }

  const handlePrescribir = (empresa) => {
    setModalPrescribir({
      isOpen: true,
      empresaId: empresa.id,
      empresaNombre: empresa.razon_social
    })
  }

  const handleVerDetalle = (empresaId) => {
    navigate(`/oal/empresa/${empresaId}`)
  }

  // KPIs
  const totalEmpresas = empresas.length
  const empresasCriticas = empresas.filter(e => 
    e.estado_riesgo === 'R4_NORMATIVO' || e.estado_riesgo === 'R4_NORMATIVO_CRITICO'
  ).length
  const empresasAlerta = empresas.filter(e => 
    e.estado_riesgo === 'R2_INICIPIENTE' || e.estado_riesgo === 'R3_SEDIMENTANDO'
  ).length
  const empresasSinCEAL = empresas.filter(e => 
    e.estado_ceal?.estado === 'SIN_DATOS' || e.estado_ceal?.estado === 'VENCIDO'
  ).length

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-voxmi-700" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-red-600">{error}</div>
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-gray-900">Dashboard OAL</h1>
        <p className="text-sm text-gray-500">Monitoreo de empresas afiliadas</p>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <p className="text-sm text-gray-500">Empresas activas</p>
          <p className="text-2xl font-bold text-gray-900">{totalEmpresas}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <p className="text-sm text-gray-500">En estado crítico</p>
          <p className="text-2xl font-bold text-red-600">{empresasCriticas}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <p className="text-sm text-gray-500">En alerta</p>
          <p className="text-2xl font-bold text-yellow-600">{empresasAlerta}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <p className="text-sm text-gray-500">Sin CEAL vigente</p>
          <p className="text-2xl font-bold text-orange-600">{empresasSinCEAL}</p>
        </div>
      </div>

      {/* Tabla de empresas */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Empresa</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Estado Riesgo</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tendencia</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Estado CEAL</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Prioridad</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Acción</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {empresas.map((emp) => (
                <tr key={emp.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div 
                      className="text-sm font-medium text-voxmi-600 hover:text-voxmi-800 hover:underline cursor-pointer"
                      onClick={() => handleVerDetalle(emp.id)}
                    >
                      {emp.razon_social}
                    </div>
                    <div className="text-xs text-gray-500">ID: {emp.id?.slice(0, 8)}...</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={cn('px-2 py-1 text-xs rounded-full', getEstadoRiesgoColor(emp.estado_riesgo))}>
                      {getEstadoRiesgoTexto(emp.estado_riesgo) || 'Sin datos'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <TendenciaBadge 
                      direccion={emp.tendencia?.direccion || '?'}
                      tendencia={emp.tendencia?.tendencia || 'sin_datos'}
                    />
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    {emp.estado_ceal?.estado === 'SIN_DATOS' ? (
                      <span className="inline-flex items-center gap-1 px-2 py-1 text-xs rounded-full bg-red-100 text-red-700">
                        ⚠️ Sin CEAL
                      </span>
                    ) : emp.estado_ceal?.estado === 'VENCIDO' ? (
                      <span className="inline-flex items-center gap-1 px-2 py-1 text-xs rounded-full bg-orange-100 text-orange-700">
                        ⚠️ Vencido
                      </span>
                    ) : (
                      <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-700">
                        OK
                      </span>
                    )}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <PrioridadBadge prioridad={prioridadesDemo[emp.id] || 'BAJA'} size="sm" />
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm">
                    <button
                      onClick={() => handlePrescribir(emp)}
                      className="text-voxmi-600 hover:text-voxmi-800 font-medium"
                    >
                      Prescribir 📧
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal de prescripción */}
      <PrescribirModal
        isOpen={modalPrescribir.isOpen}
        onClose={() => setModalPrescribir({ isOpen: false, empresaId: null, empresaNombre: '' })}
        empresaId={modalPrescribir.empresaId}
        empresaNombre={modalPrescribir.empresaNombre}
        onSuccess={() => {
          setModalPrescribir({ isOpen: false, empresaId: null, empresaNombre: '' })
          cargarEmpresas()
        }}
      />

      {/* Nota demo */}
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
        <p className="text-sm text-blue-700">
          📌 Versión Demo - En desarrollo: priorización automática, tracking de acciones, y roles diferenciados.
        </p>
      </div>
    </div>
  )
}