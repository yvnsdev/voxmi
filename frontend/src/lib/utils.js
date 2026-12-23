import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { format, formatDistanceToNow, differenceInDays } from 'date-fns'
import { es } from 'date-fns/locale'

// shadcn/ui helper para combinar clases CSS
export function cn(...inputs) {
  return twMerge(clsx(inputs))
}

// Formateo de fechas en español
export const formatFecha = (fecha) => {
  if (!fecha) return '—'
  try {
    return format(new Date(fecha), "d 'de' MMMM 'de' yyyy", { locale: es })
  } catch {
    return fecha
  }
}

export const formatFechaCorta = (fecha) => {
  if (!fecha) return '—'
  try {
    return format(new Date(fecha), 'dd/MM/yyyy', { locale: es })
  } catch {
    return fecha
  }
}

export const formatDistancia = (fecha) => {
  if (!fecha) return '—'
  try {
    return formatDistanceToNow(new Date(fecha), { locale: es, addSuffix: true })
  } catch {
    return fecha
  }
}

export const diasRestantes = (fecha) => {
  if (!fecha) return null
  return differenceInDays(new Date(fecha), new Date())
}

// Formateo de montos en pesos chilenos
export const formatCLP = (monto) => {
  if (monto === null || monto === undefined) return '—'
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    minimumFractionDigits: 0
  }).format(monto)
}

// Color según días restantes
export const colorPlazo = (dias) => {
  if (dias === null || dias === undefined) return 'text-gray-500'
  if (dias < 0) return 'text-red-600 font-medium'
  if (dias <= 15) return 'text-red-500'
  if (dias <= 30) return 'text-amber-600'
  return 'text-green-600'
}

// Texto descriptivo del plazo
export const textoPlazo = (dias) => {
  if (dias === null || dias === undefined) return 'Sin plazo'
  if (dias < 0) return `Venció hace ${Math.abs(dias)} días`
  if (dias === 0) return 'Vence hoy'
  if (dias === 1) return 'Vence mañana'
  if (dias <= 30) return `Vence en ${dias} días`
  return `Vence el ${formatFechaCorta(new Date(Date.now() + dias * 86400000))}`
}

// Calcular porcentaje con límite
export const pct = (valor, total) => {
  if (!total) return 0
  return Math.min(100, Math.round((valor / total) * 100))
}
