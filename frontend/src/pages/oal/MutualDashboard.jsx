// frontend/src/pages/oal/MutualDashboard.jsx
import React, { useState, useEffect } from 'react';
import { useMutual } from '../../hooks/useMutual';
import { useAuthStore } from '../../lib/store';
import api from '@/lib/api';
import { Link } from 'react-router-dom';
import { 
  TrendingUp, 
  AlertTriangle, 
  ClipboardCheck,
  RefreshCw,
  BarChart3,
  Loader2
} from 'lucide-react';

const MutualDashboard = () => {
  const { getEstadoCompleto, loading: mutualLoading } = useMutual();
  const orgId = useAuthStore((s) => s.getOrgId());
  
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [loading, setLoading] = useState(true);

  const fetchAll = async () => {
    setRefreshing(true);
    setError(null);
    try {
      let targetOrg = orgId;
      if (!targetOrg) {
        const response = await api.get('/organizaciones/');
        if (!response.data.success) throw new Error(response.data.error?.message);
        targetOrg = response.data.data?.[0]?.id;
      }
      if (!targetOrg) {
        setData(null);
        return;
      }
      const result = await getEstadoCompleto(targetOrg);
      if (result) {
        setData(result);
      } else {
        setError('No se pudieron cargar los datos');
      }
    } catch (err) {
      console.error('Error cargando datos:', err);
      setError(err.message || 'Error al cargar datos');
    } finally {
      setRefreshing(false);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAll();
  }, [orgId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <Loader2 size={48} className="animate-spin text-blue-500 mx-auto mb-4" />
          <p className="text-gray-600">Cargando datos del motor ABM...</p>
          <p className="text-sm text-gray-400 mt-2">Esto puede tomar unos segundos</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
          <AlertTriangle size={48} className="text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-red-700">Error al cargar datos</h2>
          <p className="text-red-600 mt-2">{error}</p>
          <button
            onClick={fetchAll}
            className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
          >
            Reintentar
          </button>
        </div>
      </div>
    );
  }

  if (!data) {
    return <div className="p-6 space-y-4"><h1 className="text-xl font-semibold">Analítica Mutual</h1><p className="text-gray-600">Registra empresas para calcular el riesgo de la cartera.</p><Link to="/oal/empresas" className="text-voxmi-700 underline">Empresas afiliadas</Link></div>;
  }

  const estado = data?.estado_empresa || {};
  const alertas = data?.alertas || [];
  const asignacion = data?.asignacion_recursos || {};
  const proyeccion = data?.proyeccion || {};
  const roi = data?.roi || {};
  const score = data?.score_cartera || {};

  // Calcular IGR desde el estado de la empresa o usar valor por defecto
  const igrPromedio = estado.igr || 0;

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Analítica Mutual</h1>
          <p className="text-sm text-gray-500 mt-1">
            Dashboard de gestión de cartera y riesgo regulatorio
          </p>
          {estado.organizacion_id && (
            <p className="text-xs text-gray-400 mt-1">
              Organización: {estado.organizacion_id.slice(0, 8)}...
            </p>
          )}
        </div>
        <button
          onClick={fetchAll}
          disabled={refreshing}
          className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
        >
          <RefreshCw size={16} className={refreshing ? 'animate-spin' : ''} />
          {refreshing ? 'Actualizando...' : 'Actualizar'}
        </button>
      </div>

      {/* Filas de resumen */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">IGR Promedio</p>
              <p className="text-2xl font-bold text-gray-900">
                {igrPromedio ? (igrPromedio * 100).toFixed(1) : '--'}%
              </p>
            </div>
            <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
              <TrendingUp size={20} className="text-blue-600" />
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            {estado.tendencia || 'Sin datos'}
          </p>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Alertas Activas</p>
              <p className="text-2xl font-bold text-gray-900">
                {alertas.length}
              </p>
            </div>
            <div className="w-10 h-10 bg-red-50 rounded-lg flex items-center justify-center">
              <AlertTriangle size={20} className="text-red-600" />
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-1">Empresas con riesgo regulatorio</p>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Visitas Prioritarias</p>
              <p className="text-2xl font-bold text-gray-900">
                {asignacion.visitas_prioritarias ?? '--'}
              </p>
            </div>
            <div className="w-10 h-10 bg-orange-50 rounded-lg flex items-center justify-center">
              <ClipboardCheck size={20} className="text-orange-600" />
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-1">Asignación de recursos</p>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500 uppercase">Proyección 24m</p>
              <p className="text-2xl font-bold text-gray-900">
                {proyeccion.total_24m ? proyeccion.total_24m.toFixed(1) : '--'}
              </p>
            </div>
            <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
              <BarChart3 size={20} className="text-blue-600" />
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            {proyeccion.incremento ? `Δ ${proyeccion.incremento}% vs 12m` : 'Eventos proyectados'}
          </p>
        </div>
      </div>

      {/* Ranking de Empresas */}
      <div className="bg-white rounded-lg border border-gray-200 p-4 mb-6">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">
          Ranking de Empresas (Top {data?.ranking_empresas?.length || 0})
        </h3>
        <div className="space-y-2">
          {data?.ranking_empresas?.length > 0 ? (
            data.ranking_empresas.slice(0, 10).map((emp, idx) => {
              const igr = emp.igr || 0;
              const nombre = emp.nombre || emp.razon_social || `Empresa ${idx + 1}`;
              const riesgo = igr >= 0.30 ? 'CRÍTICO' : igr >= 0.20 ? 'ALTO' : igr >= 0.10 ? 'MEDIO' : 'BAJO';
              const color = igr >= 0.30 ? 'bg-red-100 text-red-700' :
                            igr >= 0.20 ? 'bg-orange-100 text-orange-700' :
                            igr >= 0.10 ? 'bg-yellow-100 text-yellow-700' :
                            'bg-green-100 text-green-700';
              
              return (
                <div key={idx} className="flex items-center justify-between border-b border-gray-100 pb-2 last:border-0">
                  <div className="flex items-center gap-2 flex-1 min-w-0">
                    <span className="text-xs font-medium text-gray-400 w-5">#{idx + 1}</span>
                    <span className="text-sm font-medium text-gray-900 truncate">{nombre}</span>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <span className="text-xs text-gray-500">IGR {igr.toFixed(4)}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${color}`}>{riesgo}</span>
                  </div>
                </div>
              );
            })
          ) : (
            <p className="text-sm text-gray-500 text-center py-4">No hay empresas disponibles</p>
          )}
        </div>
      </div>

      {/* Alertas Regulatorias */}
      {alertas.length > 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Alertas Regulatorias</h3>
          <div className="space-y-2">
            {alertas.slice(0, 3).map((alerta, idx) => (
              <div key={idx} className="flex items-center justify-between border-b border-gray-100 pb-2 last:border-0">
                <div>
                  <p className="text-sm font-medium text-gray-900">{alerta.nombre}</p>
                  <p className="text-xs text-gray-500">Score: {alerta.score}</p>
                </div>
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                  alerta.nivel === 'CRITICO' ? 'bg-red-100 text-red-700' :
                  alerta.nivel === 'ALTO' ? 'bg-orange-100 text-orange-700' :
                  'bg-yellow-100 text-yellow-700'
                }`}>
                  {alerta.nivel}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default MutualDashboard;
