// frontend/src/components/oal/RankingEmpresas.jsx
import React, { useState, useEffect } from 'react';
import { useMutual } from '../../hooks/useMutual';

const RankingEmpresas = ({ topN = 5 }) => {
  const { getRankingEmpresas, loading: mutualLoading } = useMutual();
  const [empresas, setEmpresas] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchRanking = async () => {
      try {
        setLoading(true);
        const data = await getRankingEmpresas(topN);
        
        // Asegurar que data sea un array
        if (Array.isArray(data)) {
          setEmpresas(data);
        } else if (data && typeof data === 'object') {
          // Si es un objeto, intentar extraer el array
          const possibleArray = data.empresas || data.data || data.ranking || [];
          if (Array.isArray(possibleArray)) {
            setEmpresas(possibleArray);
          } else {
            console.warn('Estructura de datos inesperada:', data);
            setEmpresas([]);
          }
        } else {
          setEmpresas([]);
        }
      } catch (err) {
        console.error('Error al obtener ranking:', err);
        setError(err.message);
        setEmpresas([]);
      } finally {
        setLoading(false);
      }
    };

    fetchRanking();
  }, [getRankingEmpresas, topN]);

  const getColor = (igr) => {
    if (igr >= 0.30) return 'bg-red-100 text-red-700';
    if (igr >= 0.20) return 'bg-orange-100 text-orange-700';
    if (igr >= 0.10) return 'bg-yellow-100 text-yellow-700';
    return 'bg-green-100 text-green-700';
  };

  const getRiesgo = (igr) => {
    if (igr >= 0.30) return 'CRÍTICO';
    if (igr >= 0.20) return 'ALTO';
    if (igr >= 0.10) return 'MEDIO';
    return 'BAJO';
  };

  if (loading || mutualLoading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="space-y-2">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="flex justify-between">
              <div className="h-4 bg-gray-200 rounded w-1/2"></div>
              <div className="h-4 bg-gray-200 rounded w-1/4"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg border border-red-200 p-4">
        <p className="text-red-600 text-sm">Error al cargar ranking: {error}</p>
      </div>
    );
  }

  // Verificar que empresas sea un array
  if (!Array.isArray(empresas) || empresas.length === 0) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center justify-between">
          <span>Ranking de Empresas (Top {topN})</span>
          <span className="text-xs text-gray-400 font-normal">0 empresas</span>
        </h3>
        <p className="text-sm text-gray-500 text-center py-4">
          No hay empresas disponibles
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center justify-between">
        <span>Ranking de Empresas (Top {topN})</span>
        <span className="text-xs text-gray-400 font-normal">
          {empresas.length} empresas
        </span>
      </h3>
      <div className="space-y-2">
        {empresas.slice(0, topN).map((emp, idx) => {
          const igr = emp.igr || emp.Igr || 0;
          const nombre = emp.nombre || emp.Nombre || emp.razon_social || `Empresa ${idx + 1}`;
          const riesgo = getRiesgo(igr);
          
          return (
            <div 
              key={idx} 
              className="flex items-center justify-between border-b border-gray-100 pb-2 last:border-0 hover:bg-gray-50 p-1 rounded transition-colors cursor-pointer"
              onClick={() => {
                if (emp.id || emp.organizacion_id) {
                  window.location.href = `/empresa/${emp.id || emp.organizacion_id}`;
                }
              }}
            >
              <div className="flex items-center gap-2 flex-1 min-w-0">
                <span className="text-xs font-medium text-gray-400 w-5">
                  #{idx + 1}
                </span>
                <span className="text-sm font-medium text-gray-900 truncate">
                  {nombre}
                </span>
              </div>
              <div className="flex items-center gap-2 flex-shrink-0">
                <span className="text-xs text-gray-500">
                  IGR {igr.toFixed(4)}
                </span>
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${getColor(igr)}`}>
                  {riesgo}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default RankingEmpresas;