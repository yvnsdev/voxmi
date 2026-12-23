// frontend/src/components/swarm/SwarmNode.jsx

// Mapa de colores por estado
const COLORS = {
  R0_ESTABLE: { main: "#22c55e", light: "#86efac", dark: "#15803d" },
  R1_ALERTA: { main: "#eab308", light: "#fde047", dark: "#a16207" },
  R2_CONTAGIO: { main: "#f97316", light: "#fdba74", dark: "#c2410c" },
  R3_SEDIMENTANDO: { main: "#ef4444", light: "#fca5a5", dark: "#b91c1c" },
  R4_NORMATIVO: { main: "#a855f7", light: "#d8b4fe", dark: "#7e22ce" }
}

// Colores para centros de costo
const CENTRO_COLORS = [
  "#2563eb", "#dc2626", "#16a34a", "#ea580c", "#8b5cf6", "#ec4899", "#06b6d4"
]

const PADDING = 12;

function getRandomPositionInRect(rectX, rectY, rectWidth, rectHeight, radius) {
  const minX = rectX + radius + PADDING;
  const maxX = rectX + rectWidth - radius - PADDING;
  const minY = rectY + radius + PADDING;
  const maxY = rectY + rectHeight - radius - PADDING;

  if (minX > maxX || minY > maxY) {
    return { x: rectX + rectWidth / 2, y: rectY + rectHeight / 2 };
  }

  return {
    x: Math.random() * (maxX - minX) + minX,
    y: Math.random() * (maxY - minY) + minY
  };
}

// Ruido Browniano para movimiento constante
function brownianMotion(seed) {
  return (Math.random() - 0.5) * 1.2;
}

export function calculateTargetPosition(agent, containerRect, agentIndex, totalAgentsInCentro) {
  if (!containerRect) {
    return { x: Math.random() * 100, y: Math.random() * 100 };
  }

  const PADDING_INNER = 16;
  const innerWidth = containerRect.width - PADDING_INNER * 2;
  const innerHeight = containerRect.height - PADDING_INNER * 2;
  const minX = containerRect.x + PADDING_INNER;
  const minY = containerRect.y + PADDING_INNER;

  // PARA AGENTES ESTABLES (R0/R1): Distribución en cuadrícula
  if (agent.estado === 'R0_ESTABLE' || agent.estado === 'R1_ALERTA') {
    const total = Math.max(totalAgentsInCentro, 1);
    const cols = Math.max(2, Math.ceil(Math.sqrt(total)));
    const rows = Math.max(2, Math.ceil(total / cols));
    
    // Espaciado para que los agentes ocupen todo el contenedor
    const spacingX = innerWidth / (cols + 1);
    const spacingY = innerHeight / (rows + 1);
    
    const col = agentIndex % cols;
    const row = Math.floor(agentIndex / cols);
    
    let x = minX + spacingX * (col + 1);
    let y = minY + spacingY * (row + 1);
    
    // Ruido para que no estén perfectamente alineados
    x += (Math.random() - 0.5) * 6;
    y += (Math.random() - 0.5) * 6;
    
    x = Math.max(minX, Math.min(minX + innerWidth, x));
    y = Math.max(minY, Math.min(minY + innerHeight, y));
    
    return { x, y };
  }

  // PARA AGENTES EN RIESGO (R2/R3/R4): Atracción al centro con dispersión
  const centerX = containerRect.x + containerRect.width / 2;
  const centerY = containerRect.y + containerRect.height / 2;
  const maxRadius = Math.min(innerWidth, innerHeight) / 2.2;

  // Factor de dispersión según estado (más dispersión para que no estén tan concentrados)
  let radiusFactor;
  switch (agent.estado) {
    case "R2_CONTAGIO":
      radiusFactor = 0.5 + Math.random() * 0.4;
      break;
    case "R3_SEDIMENTANDO":
      radiusFactor = 0.3 + Math.random() * 0.3;
      break;
    case "R4_NORMATIVO":
      radiusFactor = 0.15 + Math.random() * 0.25;
      break;
    default:
      radiusFactor = 0.5 + Math.random() * 0.4;
  }

  const angle = (agentIndex / (totalAgentsInCentro || 1)) * Math.PI * 2 + (Math.random() - 0.5) * 0.8;
  const radius = maxRadius * radiusFactor;
  
  let x = centerX + radius * Math.cos(angle);
  let y = centerY + radius * Math.sin(angle);

  // Añadir ruido Browniano para dinamismo
  x += (Math.random() - 0.5) * 4;
  y += (Math.random() - 0.5) * 4;

  x = Math.max(minX, Math.min(minX + innerWidth, x));
  y = Math.max(minY, Math.min(minY + innerHeight, y));

  return { x, y };
}

export function drawSwarmNode(ctx, agent, cameraX = 0, cameraY = 0, pulse = 0, centroContainer = null) {
  let x = agent.x - cameraX;
  let y = agent.y - cameraY;

  if (isNaN(x) || isNaN(y)) return;

  const estado = agent.estado || "R0_ESTABLE";
  const colorSet = COLORS[estado] || COLORS.R0_ESTABLE;

  // Tamaño según IEP con pulso
  const iep = agent.iep || 2.5;
  const baseRadius = 4 + (iep - 2.5) * 2.5;
  const pulseEffect = Math.sin(pulse * 2.5) * 1.2;
  const radius = Math.max(3, Math.min(9, baseRadius + pulseEffect));

  // CONFINAMIENTO DENTRO DEL CONTENEDOR
  if (centroContainer && centroContainer.rect) {
    const rect = centroContainer.rect;
    const padding = radius + 2;
    const minX = rect.x + padding;
    const maxX = rect.x + rect.width - padding;
    const minY = rect.y + padding;
    const maxY = rect.y + rect.height - padding;

    if (x < minX) x = minX;
    if (x > maxX) x = maxX;
    if (y < minY) y = minY;
    if (y > maxY) y = maxY;
  }

  // Sombra/glow
  ctx.shadowBlur = 8;
  ctx.shadowColor = colorSet.main;
  
  // Círculo exterior (glow)
  ctx.beginPath();
  ctx.arc(x, y, radius + 3, 0, Math.PI * 2);
  ctx.fillStyle = colorSet.light + "30";
  ctx.fill();
  
  // Círculo principal
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fillStyle = colorSet.main;
  ctx.fill();
  
  // Borde
  ctx.strokeStyle = colorSet.dark;
  ctx.lineWidth = 1.2;
  ctx.stroke();
  
  // Centro brillante
  ctx.beginPath();
  ctx.arc(x, y, radius * 0.3, 0, Math.PI * 2);
  ctx.fillStyle = "#ffffff";
  ctx.fill();
  
  // Reset shadow
  ctx.shadowBlur = 0;
  
  // Borde de centro de costo (color consistente por centro)
  if (agent.centro_id) {
    const centroHash = agent.centro_id.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
    const centroColor = CENTRO_COLORS[centroHash % CENTRO_COLORS.length];
    
    ctx.beginPath();
    ctx.arc(x, y, radius + 3, 0, Math.PI * 2);
    ctx.strokeStyle = centroColor;
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }
}