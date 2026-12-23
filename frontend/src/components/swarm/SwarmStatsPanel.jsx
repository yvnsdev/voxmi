// frontend/src/components/swarm/SwarmStatsPanel.jsx

export default function SwarmStatsPanel({ snapshot }) {
  const stats = {
    total: snapshot?.agentes?.length || 0,
    iepPromedio: 0,
    porEstado: {}
  };

  if (snapshot?.agentes) {
    let sumaIEP = 0;
    snapshot.agentes.forEach(agente => {
      sumaIEP += agente.iep || 0;
      const estado = agente.estado || "R0_ESTABLE";
      stats.porEstado[estado] = (stats.porEstado[estado] || 0) + 1;
    });
    stats.iepPromedio = stats.total > 0 ? (sumaIEP / stats.total).toFixed(2) : 0;
  }

  const colores = {
    R0_ESTABLE: "bg-green-500",
    R1_ALERTA: "bg-yellow-500",
    R2_CONTAGIO: "bg-orange-500",
    R3_SEDIMENTANDO: "bg-red-400",
    R4_NORMATIVO: "bg-red-700"
  };

  return (
    <div className="bg-white rounded-lg shadow p-4 w-64">
      <h3 className="font-bold text-lg mb-3">Estadísticas</h3>
      <div className="mb-3">
        <p className="text-sm text-gray-500">Total agentes</p>
        <p className="text-2xl font-bold">{stats.total}</p>
      </div>
      <div className="mb-3">
        <p className="text-sm text-gray-500">IEP promedio</p>
        <p className="text-xl font-semibold">{stats.iepPromedio}</p>
      </div>
      <div>
        <p className="text-sm text-gray-500 mb-2">Estado</p>
        {Object.entries(stats.porEstado).map(([estado, count]) => (
          <div key={estado} className="flex items-center justify-between text-sm mb-1">
            <div className="flex items-center gap-2">
              <div className={`w-3 h-3 rounded-full ${colores[estado] || "bg-gray-400"}`} />
              <span>{estado}</span>
            </div>
            <span>{count}</span>
          </div>
        ))}
      </div>
    </div>
  );
}