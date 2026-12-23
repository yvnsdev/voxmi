import { useEffect, useRef, useState } from "react"
import { drawSwarmNode } from "./SwarmNode"
import SwarmLegend from "./SwarmLegend"

// ============================================================
// CONSTANTES DE CONFIGURACIÓN
// ============================================================

const CAMERA_SPEED = 0.05;
const GRID_SIZE = 48;
const ANONYMIZATION_THRESHOLD = 10;
const MICROFISH_SPEED = 1.5;
const MICROFISH_RADIUS = 12;
const MICROFISH_DAMPING = 0.92;
const CENTRO_PADDING = 15;
const AGENT_RADIUS = 5;
const MACRO_DURATION = 4000;
const RADIUS_CENTROS = 250; // Distancia fija de los centros al centro

const ESTADO_COLORS = {
  'R0_ESTABLE': '#22c55e',
  'R1_ALERTA': '#eab308',
  'R2_CONTAGIO': '#f97316',
  'R3_SEDIMENTANDO': '#ef4444',
  'R4_NORMATIVO': '#a855f7',
};

// ============================================================
// SEMILLA PARA RANDOM REPRODUCIBLE
// ============================================================

function seededRandom(seed) {
  return function() {
    seed = (seed * 9301 + 49297) % 233280;
    return seed / 233280;
  };
}

// ============================================================
// COMPONENTE PRINCIPAL
// ============================================================

export default function SwarmCanvas({
  snapshot,
  centros = [],
  selectedCentroId,
  onSelectCentro,
  isConnected,
  isSimulationComplete,
  simulationSpeed = 1,
  onPause,
  onResume,
  onReset
}) {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);
  const cameraRef = useRef({ x: 0, y: 0 });
  const containerRef = useRef(null);

  const centroPositionsRef = useRef({});
  const microfishRef = useRef({});
  const agentPositionsRef = useRef({});
  const lastMesRef = useRef(0);
  const animationStartRef = useRef(0);
  const canvasSizeRef = useRef({ width: 0, height: 0 });

  // Estado para controles
  const [isPausedLocal, setIsPausedLocal] = useState(false);
  const [isRunning, setIsRunning] = useState(true);

  // ============================================================
  // CALCULAR POSICIONES DE CENTROS (FIJAS)
  // ============================================================

  const calculateCentroPositions = (width, height) => {
    if (!centros.length) return;

    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) * 0.25;

    centros.forEach((centro, index) => {
      const angle = (index / centros.length) * Math.PI * 2 - Math.PI / 2;
      const cx = centerX + radius * Math.cos(angle);
      const cy = centerY + radius * Math.sin(angle);

      const dotacion = centro.dotacion || 0;
      const cw = Math.max(160, 180 + dotacion * 1.2);
      const ch = Math.max(120, 140 + dotacion * 1.0);

      centroPositionsRef.current[centro.id] = {
        x: cx - cw / 2,
        y: cy - ch / 2,
        width: cw,
        height: ch,
        centerX: cx,
        centerY: cy,
        dotacion,
        nombre: centro.nombre || centro.id,
        id: centro.id
      };
    });
  };

  // ============================================================
  // CALCULAR POSICIONES DE AGENTES (GRILLA)
  // ============================================================

  const calculateAgentPositions = (agentes) => {
    const newPositions = {};
    const agentsByCentro = {};

    agentes.forEach(agent => {
      const centroId = agent.centro_id;
      if (!centroId) return;
      if (!agentsByCentro[centroId]) agentsByCentro[centroId] = [];
      agentsByCentro[centroId].push(agent);
    });

    Object.entries(agentsByCentro).forEach(([centroId, centroAgents]) => {
      const container = centroPositionsRef.current[centroId];
      if (!container) return;

      const total = centroAgents.length;
      if (total === 0) return;

      const padding = CENTRO_PADDING;
      const cols = Math.ceil(Math.sqrt(total));
      const rows = Math.ceil(total / cols);

      const spacingX = (container.width - padding * 2) / (cols + 1);
      const spacingY = (container.height - padding * 2) / (rows + 1);

      centroAgents.forEach((agent, idx) => {
        const col = idx % cols;
        const row = Math.floor(idx / cols);

        let x = container.x + padding + (col + 1) * spacingX;
        let y = container.y + padding + (row + 1) * spacingY;

        const seed = parseInt(agent.id.slice(-4), 36) || idx;
        const rng = seededRandom(seed);
        x += (rng() - 0.5) * spacingX * 0.25;
        y += (rng() - 0.5) * spacingY * 0.25;

        newPositions[agent.id] = { x, y, centroId, estado: agent.estado || 'R0_ESTABLE' };
      });
    });

    return newPositions;
  };

  // ============================================================
  // ACTUALIZAR MICROFISH
  // ============================================================

  const updateMicrofish = (agentId, baseX, baseY, container) => {
    if (!microfishRef.current[agentId]) {
      const angle = Math.random() * Math.PI * 2;
      const radius = Math.random() * MICROFISH_RADIUS * 0.5;
      microfishRef.current[agentId] = {
        x: Math.cos(angle) * radius,
        y: Math.sin(angle) * radius,
        vx: (Math.random() - 0.5) * MICROFISH_SPEED * 0.3,
        vy: (Math.random() - 0.5) * MICROFISH_SPEED * 0.3
      };
      return;
    }

    const mf = microfishRef.current[agentId];
    mf.vx += (Math.random() - 0.5) * 0.4;
    mf.vy += (Math.random() - 0.5) * 0.4;
    mf.vx *= MICROFISH_DAMPING;
    mf.vy *= MICROFISH_DAMPING;

    const speed = Math.sqrt(mf.vx * mf.vx + mf.vy * mf.vy);
    if (speed > MICROFISH_SPEED) {
      mf.vx = (mf.vx / speed) * MICROFISH_SPEED;
      mf.vy = (mf.vy / speed) * MICROFISH_SPEED;
    }

    mf.x += mf.vx;
    mf.y += mf.vy;

    const dist = Math.sqrt(mf.x * mf.x + mf.y * mf.y);
    if (dist > MICROFISH_RADIUS) {
      mf.x += (0 - mf.x) * 0.06;
      mf.y += (0 - mf.y) * 0.06;
    }

    if (container) {
      const testX = baseX + mf.x;
      const testY = baseY + mf.y;
      const padding = CENTRO_PADDING + 4;
      if (testX < container.x + padding || testX > container.x + container.width - padding ||
          testY < container.y + padding || testY > container.y + container.height - padding) {
        mf.x *= 0.7;
        mf.y *= 0.7;
      }
    }
  };

  // ============================================================
  // FUNCIONES DE RENDER
  // ============================================================

  const renderBackground = (ctx, width, height) => {
    ctx.fillStyle = "#F8F9FA";
    ctx.fillRect(0, 0, width, height);

    ctx.strokeStyle = "#E9ECEF";
    ctx.lineWidth = 1;
    const camera = cameraRef.current;
    const offsetX = -(camera.x % GRID_SIZE);
    const offsetY = -(camera.y % GRID_SIZE);

    for (let x = offsetX; x < width; x += GRID_SIZE) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, height);
      ctx.stroke();
    }
    for (let y = offsetY; y < height; y += GRID_SIZE) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(width, y);
      ctx.stroke();
    }
  };

  const renderCentros = (ctx, width, height) => {
    const camera = cameraRef.current;

    Object.values(centroPositionsRef.current).forEach(container => {
      const { x, y, width: cw, height: ch, id, nombre, dotacion } = container;
      const isSelected = selectedCentroId === id;
      const rectX = x - camera.x;
      const rectY = y - camera.y;

      // Verificar si está visible
      if (rectX + cw < 0 || rectX > width || rectY + ch < 0 || rectY > height) return;

      ctx.shadowColor = "rgba(0,0,0,0.05)";
      ctx.shadowBlur = 10;
      ctx.shadowOffsetX = 0;
      ctx.shadowOffsetY = 4;

      ctx.beginPath();
      ctx.roundRect(rectX, rectY, cw, ch, 12);
      ctx.fillStyle = isSelected ? "rgba(56, 189, 248, 0.08)" : "rgba(241, 245, 249, 0.6)";
      ctx.fill();
      ctx.shadowColor = "transparent";

      ctx.lineWidth = isSelected ? 3 : 1.5;
      ctx.strokeStyle = isSelected ? "rgba(56, 189, 248, 0.8)" : "rgba(148, 163, 184, 0.5)";
      ctx.stroke();

      ctx.fillStyle = "#1e293b";
      ctx.font = "600 13px Inter, system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(nombre, rectX + cw / 2, rectY + 10);

      ctx.fillStyle = "#64748b";
      ctx.font = "10px Inter, system-ui, sans-serif";
      ctx.textBaseline = "bottom";
      ctx.fillText(`${dotacion} trabajadores`, rectX + cw / 2, rectY + ch - 8);

      if (dotacion < ANONYMIZATION_THRESHOLD && dotacion > 0) {
        ctx.fillStyle = "rgba(148, 163, 184, 0.15)";
        ctx.beginPath();
        ctx.roundRect(rectX + 10, rectY + ch - 36, cw - 20, 22, 6);
        ctx.fill();

        ctx.fillStyle = "#64748b";
        ctx.font = "9px Inter, system-ui, sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("🔒 Datos anonimizados", rectX + cw / 2, rectY + ch - 25);
      }
    });
  };

  const renderAgentes = (ctx, agentes, width, height, pulse) => {
    const camera = cameraRef.current;
    const agentesPorCentro = {};

    agentes.forEach(agent => {
      const centroId = agent.centro_id;
      if (!centroId) return;
      if (!agentesPorCentro[centroId]) agentesPorCentro[centroId] = [];
      agentesPorCentro[centroId].push(agent);
    });

    Object.entries(agentesPorCentro).forEach(([centroId, centroAgentes]) => {
      const container = centroPositionsRef.current[centroId];
      if (!container) return;

      centroAgentes.forEach((agent, idx) => {
        const pos = agentPositionsRef.current[agent.id];
        if (!pos) return;

        updateMicrofish(agent.id, pos.x, pos.y, container);
        const mf = microfishRef.current[agent.id] || { x: 0, y: 0 };

        let finalX = pos.x + mf.x * 0.6;
        let finalY = pos.y + mf.y * 0.6;

        const padding = CENTRO_PADDING + 2;
        finalX = Math.max(container.x + padding, Math.min(container.x + container.width - padding, finalX));
        finalY = Math.max(container.y + padding, Math.min(container.y + container.height - padding, finalY));

        const screenX = finalX - camera.x;
        const screenY = finalY - camera.y;

        if (screenX < -20 || screenX > width + 20 || screenY < -20 || screenY > height + 20) return;

        const estado = agent.estado || 'R0_ESTABLE';
        const color = ESTADO_COLORS[estado] || '#94a3b8';
        const iep = agent.iep || 0;
        const pulseOffset = Math.sin(pulse + idx * 0.1) * 0.5;

        let radius = AGENT_RADIUS;
        if (estado === 'R4_NORMATIVO') radius = AGENT_RADIUS * 1.3;
        else if (estado === 'R3_SEDIMENTANDO') radius = AGENT_RADIUS * 1.15;
        else if (estado === 'R1_ALERTA') radius = AGENT_RADIUS * 0.9;

        ctx.shadowColor = "rgba(0,0,0,0.1)";
        ctx.shadowBlur = 4;
        ctx.shadowOffsetX = 0;
        ctx.shadowOffsetY = 2;

        const gradient = ctx.createRadialGradient(screenX, screenY, 0, screenX, screenY, radius * 2);
        gradient.addColorStop(0, color + '40');
        gradient.addColorStop(1, 'transparent');
        ctx.shadowColor = "transparent";
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(screenX, screenY, radius * 2 + pulseOffset, 0, Math.PI * 2);
        ctx.fill();

        ctx.shadowColor = "rgba(0,0,0,0.15)";
        ctx.shadowBlur = 8;
        ctx.shadowOffsetX = 0;
        ctx.shadowOffsetY = 2;

        ctx.beginPath();
        ctx.arc(screenX, screenY, radius + pulseOffset * 0.2, 0, Math.PI * 2);
        ctx.fillStyle = color;
        ctx.fill();

        ctx.shadowColor = "transparent";
        ctx.strokeStyle = 'rgba(255,255,255,0.4)';
        ctx.lineWidth = 1.5;
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(screenX - radius * 0.25, screenY - radius * 0.25, radius * 0.25, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(255,255,255,0.5)';
        ctx.fill();
      });
    });
  };

  const renderHUD = (ctx, width, height, agentes, totalAgentes, mesActual, iepGlobal) => {
    // HUD izquierdo
    const hudX = 16;
    const hudY = 16;
    const hudWidth = 240;

    ctx.shadowColor = "rgba(0,0,0,0.08)";
    ctx.shadowBlur = 20;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 4;

    ctx.beginPath();
    ctx.roundRect(hudX, hudY, hudWidth, 150, 16);
    ctx.fillStyle = 'rgba(255,255,255,0.92)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(226, 232, 240, 0.8)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.shadowColor = "transparent";

    // Título con estado de conexión
    ctx.fillStyle = "#0f172a";
    ctx.font = "600 15px Inter, system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText("🐝 Swarm ABM", hudX + 14, hudY + 12);

    const dotColor = isConnected ? '#22c55e' : '#ef4444';
    ctx.beginPath();
    ctx.arc(hudX + hudWidth - 22, hudY + 22, 6, 0, Math.PI * 2);
    ctx.fillStyle = dotColor;
    ctx.fill();
    ctx.fillStyle = isConnected ? '#22c55e' : '#ef4444';
    ctx.font = "10px Inter, system-ui, sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText(isConnected ? '● Conectado' : '● Desconectado', hudX + hudWidth - 34, hudY + 22);

    // Métricas
    const metrics = [
      { label: 'Agentes', value: totalAgentes || 0, color: '#0f172a' },
      { label: 'Mes', value: mesActual || 0, color: '#0ea5e9' },
      { label: 'IEP', value: iepGlobal ? iepGlobal.toFixed(2) : '0.00', color: '#8b5cf6' }
    ];

    metrics.forEach((m, idx) => {
      const x = hudX + 14 + idx * 76;
      const y = hudY + 44;
      ctx.fillStyle = '#94a3b8';
      ctx.font = "9px Inter, system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(m.label, x + 32, y);

      ctx.fillStyle = m.color;
      ctx.font = "600 18px Inter, system-ui, sans-serif";
      ctx.textBaseline = "bottom";
      ctx.fillText(m.value, x + 32, y + 46);
    });

    // Línea separadora
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(hudX + 14, hudY + 98);
    ctx.lineTo(hudX + hudWidth - 14, hudY + 98);
    ctx.stroke();

    // Controles
    const statusText = isSimulationComplete ? '✅ Completada' :
                      (isConnected ? '🔄 En curso' : '⏸️ Esperando');

    ctx.fillStyle = '#64748b';
    ctx.font = "11px Inter, system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(statusText, hudX + 14, hudY + 108);

    // Botones de control (dibujados pero clicables en el DOM)
    const btnY = hudY + 108;
    const btnX1 = hudX + hudWidth - 150;
    const btnX2 = hudX + hudWidth - 100;
    const btnX3 = hudX + hudWidth - 50;

    ctx.fillStyle = '#e2e8f0';
    ctx.beginPath();
    ctx.roundRect(btnX1, btnY, 40, 26, 6);
    ctx.fill();
    ctx.fillStyle = '#0f172a';
    ctx.font = "11px Inter, system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("⏸", btnX1 + 20, btnY + 13);

    ctx.fillStyle = '#e2e8f0';
    ctx.beginPath();
    ctx.roundRect(btnX2, btnY, 40, 26, 6);
    ctx.fill();
    ctx.fillStyle = '#0f172a';
    ctx.fillText("▶", btnX2 + 20, btnY + 13);

    ctx.fillStyle = '#fee2e2';
    ctx.beginPath();
    ctx.roundRect(btnX3, btnY, 40, 26, 6);
    ctx.fill();
    ctx.fillStyle = '#ef4444';
    ctx.fillText("⟳", btnX3 + 20, btnY + 13);

    // ============================================================
    // HUD DERECHO - Distribución por estado
    // ============================================================

    const hudRightX = width - 220 - 16;
    const hudRightY = 16;
    const hudRightWidth = 220;

    ctx.shadowColor = "rgba(0,0,0,0.08)";
    ctx.shadowBlur = 20;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 4;

    ctx.beginPath();
    ctx.roundRect(hudRightX, hudRightY, hudRightWidth, 200, 16);
    ctx.fillStyle = 'rgba(255,255,255,0.92)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(226, 232, 240, 0.8)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.shadowColor = "transparent";

    ctx.fillStyle = "#0f172a";
    ctx.font = "600 13px Inter, system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText("📊 Distribución por estado", hudRightX + 14, hudRightY + 12);

    const total = agentes.length || 1;
    const distribucion = {
      R0_ESTABLE: 0, R1_ALERTA: 0, R2_CONTAGIO: 0, R3_SEDIMENTANDO: 0, R4_NORMATIVO: 0
    };
    agentes.forEach(a => {
      const estado = a.estado || 'R0_ESTABLE';
      if (distribucion[estado] !== undefined) distribucion[estado]++;
    });

    const estados = [
      { key: 'R0_ESTABLE', label: '🌿 Estable', color: '#22c55e' },
      { key: 'R1_ALERTA', label: '⚠️ Alerta', color: '#eab308' },
      { key: 'R2_CONTAGIO', label: '🔥 Riesgo', color: '#f97316' },
      { key: 'R3_SEDIMENTANDO', label: '💀 Crítico', color: '#ef4444' },
      { key: 'R4_NORMATIVO', label: '⚡ Urgente', color: '#a855f7' }
    ];

    estados.forEach((estado, idx) => {
      const value = distribucion[estado.key] || 0;
      const percent = (value / total) * 100;
      const y = hudRightY + 40 + idx * 30;

      ctx.fillStyle = '#334155';
      ctx.font = "11px Inter, system-ui, sans-serif";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(estado.label, hudRightX + 14, y + 10);

      ctx.fillStyle = '#0f172a';
      ctx.font = "600 11px Inter, system-ui, sans-serif";
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText(value.toString(), hudRightX + hudRightWidth - 14, y + 10);

      const barX = hudRightX + 14 + 90;
      const barY = y + 4;
      const barWidth = hudRightWidth - 14 - 14 - 90 - 50;

      ctx.beginPath();
      ctx.roundRect(barX, barY, barWidth, 10, 5);
      ctx.fillStyle = '#f1f5f9';
      ctx.fill();

      if (percent > 0) {
        ctx.beginPath();
        ctx.roundRect(barX, barY, Math.max(4, (percent / 100) * barWidth), 10, 5);
        ctx.fillStyle = estado.color;
        ctx.fill();
      }
    });
  };

  // ============================================================
  // BOTONES DE CONTROL (DOM)
  // ============================================================

  const handlePause = () => {
    if (onPause) onPause();
    setIsPausedLocal(true);
    setIsRunning(false);
  };

  const handleResume = () => {
    if (onResume) onResume();
    setIsPausedLocal(false);
    setIsRunning(true);
  };

  const handleReset = () => {
    if (onReset) onReset();
    setIsPausedLocal(false);
    setIsRunning(true);
    cameraRef.current = { x: 0, y: 0 };
  };

  // ============================================================
  // LOOP PRINCIPAL DE RENDER
  // ============================================================

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    let width = canvas.offsetWidth;
    let height = canvas.offsetHeight;
    canvas.width = width;
    canvas.height = height;
    canvasSizeRef.current = { width, height };

    calculateCentroPositions(width, height);

    const render = (timestamp) => {
      const currentTime = performance.now();

      const agentes = snapshot?.agentes || [];
      const mesActual = snapshot?.mes_actual || 0;
      const iepGlobal = snapshot?.iep_global || 0;
      const totalAgentes = agentes.length;

      // ============================================================
      // DETECTAR CAMBIO DE MES
      // ============================================================
      if (mesActual !== lastMesRef.current) {
        agentPositionsRef.current = calculateAgentPositions(agentes);
        lastMesRef.current = mesActual;
        animationStartRef.current = currentTime;

        agentes.forEach(agent => {
          if (!microfishRef.current[agent.id]) {
            const angle = Math.random() * Math.PI * 2;
            const radius = Math.random() * MICROFISH_RADIUS * 0.5;
            microfishRef.current[agent.id] = {
              x: Math.cos(angle) * radius,
              y: Math.sin(angle) * radius,
              vx: (Math.random() - 0.5) * MICROFISH_SPEED * 0.3,
              vy: (Math.random() - 0.5) * MICROFISH_SPEED * 0.3
            };
          }
        });

        const currentIds = new Set(agentes.map(a => a.id));
        Object.keys(microfishRef.current).forEach(id => {
          if (!currentIds.has(id)) delete microfishRef.current[id];
        });
      }

      // ============================================================
      // ACTUALIZAR CÁMARA - CENTRADA EN LOS CENTROS
      // ============================================================
      // Calcular centro de los centros de costo (no de los agentes)
      const centroValues = Object.values(centroPositionsRef.current);
      if (centroValues.length > 0) {
        let avgX = 0, avgY = 0;
        centroValues.forEach(c => {
          avgX += c.centerX;
          avgY += c.centerY;
        });
        avgX /= centroValues.length;
        avgY /= centroValues.length;

        const targetX = avgX - width / 2;
        const targetY = avgY - height / 2;
        cameraRef.current.x += (targetX - cameraRef.current.x) * CAMERA_SPEED;
        cameraRef.current.y += (targetY - cameraRef.current.y) * CAMERA_SPEED;
      }

      // ============================================================
      // RENDERIZAR
      // ============================================================
      ctx.clearRect(0, 0, width, height);

      renderBackground(ctx, width, height);

      if (Object.keys(centroPositionsRef.current).length > 0) {
        renderCentros(ctx, width, height);
      }

      if (agentes.length > 0 && Object.keys(agentPositionsRef.current).length > 0) {
        const pulse = currentTime / 1000;
        renderAgentes(ctx, agentes, width, height, pulse);
      }

      renderHUD(ctx, width, height, agentes, totalAgentes, mesActual, iepGlobal);

      animationRef.current = requestAnimationFrame(render);
    };

    animationRef.current = requestAnimationFrame(render);

    const handleResize = () => {
      width = canvas.offsetWidth;
      height = canvas.offsetHeight;
      canvas.width = width;
      canvas.height = height;
      canvasSizeRef.current = { width, height };
      calculateCentroPositions(width, height);
    };

    window.addEventListener('resize', handleResize);

    const handleCanvasClick = (event) => {
      const rect = canvas.getBoundingClientRect();
      const clickX = event.clientX - rect.left + cameraRef.current.x;
      const clickY = event.clientY - rect.top + cameraRef.current.y;

      for (const [centroId, container] of Object.entries(centroPositionsRef.current)) {
        if (clickX >= container.x && clickX <= container.x + container.width &&
            clickY >= container.y && clickY <= container.y + container.height) {
          onSelectCentro?.(centroId);
          return;
        }
      }
      onSelectCentro?.(null);
    };

    canvas.addEventListener('click', handleCanvasClick);

    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
      window.removeEventListener('resize', handleResize);
      canvas.removeEventListener('click', handleCanvasClick);
    };
  }, [snapshot, centros, selectedCentroId, onSelectCentro, isConnected, isSimulationComplete]);

  // ============================================================
  // RENDER DEL COMPONENTE CON BOTONES DOM
  // ============================================================

  return (
    <div className="relative w-full h-screen overflow-hidden bg-gray-100" ref={containerRef}>
      <canvas ref={canvasRef} className="w-full h-full" />

      {/* Controles flotantes - BOTONES FUNCIONALES */}
      <div className="absolute bottom-6 left-1/2 -translate-x-1/2 z-30 flex items-center gap-2 rounded-2xl bg-white/95 backdrop-blur-sm border border-gray-200 px-3 py-2 shadow-lg">
        <button
          onClick={handlePause}
          className="px-4 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          disabled={!isConnected || isSimulationComplete}
        >
          ⏸ Pausar
        </button>
        <button
          onClick={handleResume}
          className="px-4 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          disabled={!isConnected || isSimulationComplete}
        >
          ▶ Reanudar
        </button>
        <button
          onClick={handleReset}
          className="px-4 py-1.5 text-sm font-medium text-red-600 hover:bg-red-50 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          disabled={!isConnected}
        >
          ⟳ Reiniciar
        </button>
        <span className="w-px h-6 bg-gray-200" />
        <span className="text-xs text-gray-400">
          {isConnected ? (isSimulationComplete ? '✅ Completado' : '🟢 En vivo') : '⚪ Desconectado'}
        </span>
      </div>
    </div>
  );
}

// ============================================================
// POLYFILL roundRect
// ============================================================

if (!CanvasRenderingContext2D.prototype.roundRect) {
  CanvasRenderingContext2D.prototype.roundRect = function(x, y, w, h, radii) {
    const r = typeof radii === 'number' ? radii : (radii || 0);
    this.moveTo(x + r, y);
    this.lineTo(x + w - r, y);
    this.quadraticCurveTo(x + w, y, x + w, y + r);
    this.lineTo(x + w, y + h - r);
    this.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    this.lineTo(x + r, y + h);
    this.quadraticCurveTo(x, y + h, x, y + h - r);
    this.lineTo(x, y + r);
    this.quadraticCurveTo(x, y, x + r, y);
    this.closePath();
    return this;
  };
}