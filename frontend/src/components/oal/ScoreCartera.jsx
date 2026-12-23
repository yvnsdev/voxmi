// frontend/src/components/oal/ScoreCartera.jsx
import React, { useState, useEffect } from 'react';
import { useMutual } from '../../hooks/useMutual';

const ScoreCartera = () => {
  const { getScoreCartera, loading: mutualLoading } = useMutual();
  const [scoreData, setScoreData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchScore = async () => {
      try {
        setLoading(true);
        const data = await getScoreCartera();
        setScoreData(data);
      } catch (err) {
        console.error('Error al obtener score de cartera:', err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchScore();
  }, [getScoreCartera]);

  if (loading || mutualLoading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            <div className="h-8 bg-gray-200 rounded w-16"></div>
            <div className="h-3 bg-gray-200 rounded w-24"></div>
          </div>
          <div className="w-20 h-20 bg-gray-200 rounded-full"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg border border-red-200 p-4">
        <p className="text-red-600 text-sm">Error al cargar score: {error}</p>
      </div>
    );
  }

  if (!scoreData) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <p className="text-sm text-gray-500 text-center py-4">No hay datos disponibles</p>
      </div>
    );
  }

  const getColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <h3 className="text-sm font-semibold text-gray-700 mb-3">Score de Cartera</h3>
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <p className="text-2xl font-bold text-gray-900">{scoreData?.nivel || 'B+'}</p>
            <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${getColor(scoreData?.score || 78)}`}>
              {scoreData?.score || 78}%
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Riesgo: {scoreData?.riesgo || 'Moderado'}
          </p>
          <p className="text-xs text-gray-400 mt-2">
            Tendencia: <span className="capitalize">{scoreData?.tendencia || 'estable'}</span>
          </p>
        </div>
        <div className="w-20 h-20 rounded-full bg-green-100 flex items-center justify-center">
          <div className="text-center">
            <span className="text-2xl font-bold text-green-600">
              {((scoreData?.igr_promedio || 0.2781) * 100).toFixed(1)}%
            </span>
            <p className="text-[8px] text-gray-500">IGR</p>
          </div>
        </div>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-2">
        <div className="bg-gray-50 rounded-lg p-2 text-center">
          <p className="text-xs text-gray-500">IGR Promedio</p>
          <p className="text-sm font-semibold text-gray-900">
            {(scoreData?.igr_promedio || 0).toFixed(4)}
          </p>
        </div>
        <div className="bg-gray-50 rounded-lg p-2 text-center">
          <p className="text-xs text-gray-500">IEP Promedio</p>
          <p className="text-sm font-semibold text-gray-900">
            {(scoreData?.iep_promedio || 0).toFixed(4)}
          </p>
        </div>
      </div>
    </div>
  );
};

export default ScoreCartera;