// frontend/src/components/icd/ICDAlertas.jsx
import { useState, useEffect } from 'react';
import { icdApi } from '../../services/icdApi';
import { AlertTriangle, CheckCircle } from 'lucide-react';

export function ICDAlertas({ organizacionId, onAlertaResuelta }) {
  const [alertas, setAlertas] = useState([]);
  const [loading, setLoading] = useState(true);
  const [resolviendo, setResolviendo] = useState(null);

  const cargarAlertas = async () => {
    try {
      setLoading(true);
      const response = await icdApi.getAlertas(organizacionId);
      setAlertas(response.data?.data?.alertas || []);
    } catch (error) {
      console.error('Error cargando alertas:', error);
    } finally {
      setLoading(false);
    }
  };

  const resolverAlerta = async (alertaId) => {
    try {
      setResolviendo(alertaId);
      await icdApi.resolverAlerta(alertaId);
      await cargarAlertas();
      if (onAlertaResuelta) onAlertaResuelta(alertaId);
    } catch (error) {
      console.error('Error resolviendo alerta:', error);
    } finally {
      setResolviendo(null);
    }
  };

  useEffect(() => {
    if (organizacionId) {
      cargarAlertas();
    }
  }, [organizacionId]);

  if (loading) {
    return (
      <div className="bg-white rounded-lg border p-4">
        <div className="animate-pulse flex space-x-4">
          <div className="flex-1 space-y-2">
            <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          </div>
        </div>
      </div>
    );
  }

  if (alertas.length === 0) {
    return (
      <div className="bg-green-50 border border-green-200 rounded-lg p-4">
        <div className="flex items-center gap-2">
          <CheckCircle className="h-5 w-5 text-green-600" />
          <span className="text-green-700">No hay alertas activas</span>
        </div>
      </div>
    );
  }

  const alertasKarin = alertas.filter(a => a.tipo_alerta === 'LEY_KARIN');
  const alertasCriticas = alertas.filter(a => a.tipo_alerta === 'CONCENTRACION_CRITICA');

  return (
    <div className="space-y-3">
      {alertasKarin.map(alerta => (
        <div key={alerta.id} className="bg-red-50 border-l-4 border-red-600 rounded-lg p-3">
          <div className="flex items-start justify-between">
            <div className="flex items-start gap-2">
              <AlertTriangle className="h-5 w-5 text-red-600 mt-0.5" />
              <div>
                <p className="font-semibold text-red-800">⚠️ ALERTA LEY KARIN</p>
                <p className="text-sm text-red-700">
                  Unidad: {alerta.unidad_nombre}<br />
                  Dimensión: {alerta.dimension}<br />
                  ICD: {alerta.icd_valor?.toFixed(2)}x
                </p>
                <p className="text-xs text-red-600 mt-1">
                  Se requiere activar protocolo de investigación.
                </p>
              </div>
            </div>
            <button
              onClick={() => resolverAlerta(alerta.id)}
              disabled={resolviendo === alerta.id}
              className="text-xs bg-red-100 text-red-700 px-2 py-1 rounded hover:bg-red-200"
            >
              {resolviendo === alerta.id ? '...' : 'Resolver'}
            </button>
          </div>
        </div>
      ))}

      {alertasCriticas.map(alerta => (
        <div key={alerta.id} className="bg-orange-50 border-l-4 border-orange-500 rounded-lg p-3">
          <div className="flex items-start justify-between">
            <div className="flex items-start gap-2">
              <AlertTriangle className="h-5 w-5 text-orange-600 mt-0.5" />
              <div>
                <p className="font-semibold text-orange-800">🔴 CONCENTRACIÓN CRÍTICA</p>
                <p className="text-sm text-orange-700">
                  Unidad: {alerta.unidad_nombre}<br />
                  Dimensión: {alerta.dimension}<br />
                  ICD: {alerta.icd_valor?.toFixed(2)}x
                </p>
              </div>
            </div>
            <button
              onClick={() => resolverAlerta(alerta.id)}
              disabled={resolviendo === alerta.id}
              className="text-xs bg-orange-100 text-orange-700 px-2 py-1 rounded hover:bg-orange-200"
            >
              {resolviendo === alerta.id ? '...' : 'Resolver'}
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}