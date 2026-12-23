import { useState } from 'react'
import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import { CentrosCostoEditor } from '@/components/normativo/CentrosCostoEditor'
import { CargaCEALModal } from '@/components/normativo/CargaCEALModal'
import { CargaLicenciasModal } from '@/components/normativo/CargaLicenciasModal'
import { cn } from '@/lib/utils'
import { Building2, FileText, ClipboardList, Settings, Users } from 'lucide-react'
import { CargaTrabajadores } from '@/components/normativo/CargaTrabajadores'


const TABS = [
  { key: 'centros', label: 'Centros de costo', icono: Building2,
    descripcion: 'Configure las unidades de análisis de su organización' },
  { key: 'trabajadores', label: 'Trabajadores', icono: Users,
    descripcion: 'Gestione los trabajadores de su organización' }, // Nueva pestaña
  { key: 'ceal', label: 'CEAL-SM', icono: ClipboardList,
    descripcion: 'Cargue los resultados del cuestionario' },
  { key: 'licencias', label: 'Licencias', icono: FileText,
    descripcion: 'Registre licencias por salud mental' },
]

export default function ConfiguracionPage() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [tabActiva, setTabActiva] = useState('centros')
  const [modalCEAL, setModalCEAL] = useState(false)
  const [modalLicencias, setModalLicencias] = useState(false)

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Configuración"
        subtitulo="Administre los datos de su organización"
      />

      <div className="flex-1 overflow-auto p-6">
        {/* Tabs */}
        <div className="flex gap-1 mb-6 bg-gray-100 rounded-lg p-1">
          {TABS.map(tab => (
            <button
              key={tab.key}
              onClick={() => setTabActiva(tab.key)}
              className={cn(
                'flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-md text-sm transition-all duration-200',
                tabActiva === tab.key
                  ? 'bg-white text-gray-900 shadow-sm font-medium'
                  : 'text-gray-500 hover:text-gray-700'
              )}
            >
              <tab.icono size={16} />
              {tab.label}
            </button>
          ))}
        </div>

        {/* Contenido por tab */}
        {tabActiva === 'centros' && (
          <div className="space-y-4">
            <p className="text-sm text-gray-500">{TABS[0].descripcion}</p>
            <CentrosCostoEditor />
          </div>
        )}

        {tabActiva === 'ceal' && (
          <div className="space-y-4">
            <p className="text-sm text-gray-500">{TABS.find(t => t.key === 'ceal')?.descripcion}</p>
            <div className="bg-white rounded-xl border border-gray-200 p-8 text-center">
              <ClipboardList size={32} className="text-gray-300 mx-auto mb-4" />
              <p className="text-sm text-gray-700 font-medium mb-1">
                Cuestionario CEAL-SM
              </p>
              <p className="text-xs text-gray-400 mb-4">
                Cargue el archivo Excel descargado de la plataforma SUSESO
              </p>
              <button
                onClick={() => setModalCEAL(true)}
                className="text-sm px-4 py-2 bg-voxmi-700 text-white rounded-lg hover:bg-voxmi-600 transition-colors"
              >
                Cargar CEAL-SM
              </button>
            </div>
          </div>
        )}

        {tabActiva === 'trabajadores' && ( // Nuevo contenido para la pestaña de trabajadores
          <div className="space-y-4">
            <p className="text-sm text-gray-500">{TABS.find(t => t.key === 'trabajadores')?.descripcion}</p>
            <div className="bg-white rounded-xl border border-gray-200 p-8">
              <CargaTrabajadores organizacionId={orgId} />
            </div>
          </div>
        )}

        {tabActiva === 'licencias' && (
          <div className="space-y-4">
            <p className="text-sm text-gray-500">{TABS.find(t => t.key === 'licencias')?.descripcion}</p>
            <div className="bg-white rounded-xl border border-gray-200 p-8 text-center">
              <FileText size={32} className="text-gray-300 mx-auto mb-4" />
              <p className="text-sm text-gray-700 font-medium mb-1">
                Licencias por salud mental
              </p>
              <p className="text-xs text-gray-400 mb-4">
                Registre el número de licencias médicas por período
              </p>
              <button
                onClick={() => setModalLicencias(true)}
                className="text-sm px-4 py-2 bg-voxmi-700 text-white rounded-lg hover:bg-voxmi-600 transition-colors"
              >
                Registrar licencias
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modales */}
      {modalCEAL && (
        <CargaCEALModal open={modalCEAL} onClose={() => setModalCEAL(false)} />
      )}
      {modalLicencias && (
        <CargaLicenciasModal open={modalLicencias} onClose={() => setModalLicencias(false)} />
      )}
    </div>
  )
}