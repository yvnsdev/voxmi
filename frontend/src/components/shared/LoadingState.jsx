import { Skeleton } from '@/components/ui/skeleton'

export function LoadingFullPage() {
  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="flex flex-col items-center gap-3">
        <div className="w-8 h-8 bg-voxmi-700 rounded-lg animate-pulse" />
        <p className="text-sm text-gray-400">Cargando...</p>
      </div>
    </div>
  )
}

export function LoadingKPIs({ count = 4 }) {
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="bg-white rounded-xl border border-gray-200 p-4">
          <Skeleton className="h-3 w-24 mb-2" />
          <Skeleton className="h-7 w-16" />
        </div>
      ))}
    </div>
  )
}

export function LoadingTabla({ filas = 5 }) {
  return (
    <div className="space-y-3">
      {Array.from({ length: filas }).map((_, i) => (
        <div key={i} className="flex items-center gap-4 py-3 border-b border-gray-100">
          <Skeleton className="h-4 w-4 rounded-full" />
          <Skeleton className="h-4 flex-1" />
          <Skeleton className="h-4 w-20" />
          <Skeleton className="h-4 w-16" />
        </div>
      ))}
    </div>
  )
}