// frontend/src/components/oal/RankingCC.jsx
import React, { useState, useEffect } from 'react';
import { useMutual } from '../../hooks/useMutual';

const RankingCC = ({ topN = 5, onSelectCC }) => {
  const { getRankingCC, loading: mutualLoading } = useMutual();
  const [centros, setCentros] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchRankingCC = async () => {
      try {
        setLoading(true);
        const data = await getRankingCC(topN);
        
        // Asegurar que data sea un array
        if (Array.isArray(data)) {
          setCentros(data);
        } else if (data && typeof data === 'object') {
          // Si es un objeto, intentar extraer el array
          const possibleArray = data.centros || data.data || data.ranking || [];
          if (Array.isArray(possibleArray)) {
            setCentros(possibleArray);
          } else {
            console.warn('Estructura de datos inesperada en RankingCC:', data);
            setCentros([]);
          }
        } else {
          setCentros([]);
        }
      } catch (err) {
        console.error('Error al obtener ranking CC:', err);
        setError(err.message);
        setCentros([]);
      } finally {
        setLoading(false);
      }
    };

    fetchRankingCC();
  }, [getRankingCC, topN]);

  const getColor = (score) => {
    if (score >= 80) return 'bg-green-100 text-green-700';
    if (score >= 60) return 'bg-yellow-100 text-yellow-700';
    return 'bg-red-100 text-red-700';
  };

  if (loading || mutualLoading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="space-y-2">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="flex justify-between">
              <div className="h-4 bg-gray-200 rounded w-1/3"></div>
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
        <p className="text-red-600 text-sm">Error al cargar ranking CC: {error}</p>
      </div>
    );
  }

  if (!Array.isArray(centros) || centros.length === 0) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">
          Ranking de Centros de Costo
        </h3>
        <p className="text-sm text-gray-500 text-center py-4">
          No hay centros de costo disponibles
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <h3 className="text-sm font-semibold text-gray-700 mb-3">
        Ranking de Centros de Costo
      </h3>
      <div className="space-y-2">
        {centros.slice(0, topN).map((cc, idx) => {
          const score = cc.score || 0;
          const nombre = cc.nombre || `CC ${cc.id || idx + 1}`;
          
          return (
            <div 
              key={cc.id || idx}
              className="flex items-center justify-between border-b border-gray-100 pb-2 last:border-0 cursor-pointer hover:bg-gray-50 p-1 rounded transition-colors"
              onClick={() => onSelectCC && onSelectCC(cc.id)}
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
                  IGR {cc.igr ? cc.igr.toFixed(3) : 'N/A'}
                </span>
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${getColor(score)}`}>
                  Score {score}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default RankingCC;