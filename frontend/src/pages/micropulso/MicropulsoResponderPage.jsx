import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { micropulsosAPI } from '@/lib/api';
import { useToast } from '@/components/ui/use-toast';
import { Button } from '@/components/ui/button';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Label } from '@/components/ui/label';
import { Skeleton } from '@/components/ui/skeleton';

export default function MicropulsoResponderPage() {
  const { token } = useParams();
  const navigate = useNavigate();
  const { toast } = useToast();

  const [preguntas, setPreguntas] = useState([]);
  const [respuestas, setRespuestas] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const [micropulsoInfo, setMicropulsoInfo] = useState(null);

  useEffect(() => {
    if (!token) {
      setError('Token de micropulso no proporcionado.');
      setLoading(false);
      return;
    }

    const fetchPreguntas = async () => {
      try {
        setLoading(true);
        const res = await micropulsosAPI.getPreguntas(token);
        if (res.data.success) {
          setPreguntas(res.data.data.preguntas);
          setMicropulsoInfo(res.data.data.info);
          // Inicializar respuestas si no hay ninguna cargada
          const initialResponses = {};
          res.data.data.preguntas.forEach(p => {
            initialResponses[p.codigo] = ''; // O un valor por defecto si aplica
          });
          setRespuestas(initialResponses);
        } else {
          setError(res.data.error?.message || 'Error al cargar las preguntas.');
        }
      } catch (err) {
        setError(err.message || 'Error de conexión al cargar las preguntas.');
      } finally {
        setLoading(false);
      }
    };

    fetchPreguntas();
  }, [token]);

  const handleRespuestaChange = (codigoPregunta, valor) => {
    setRespuestas(prev => ({ ...prev, [codigoPregunta]: parseInt(valor) }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    // Validar que todas las preguntas han sido respondidas
    const preguntasNoRespondidas = preguntas.filter(p => !respuestas[p.codigo]);
    if (preguntasNoRespondidas.length > 0) {
      toast({
        title: 'Respuestas incompletas',
        description: 'Por favor, responde todas las preguntas antes de enviar.',
        variant: 'destructive',
      });
      return;
    }

    setEnviando(true);
    try {
      const res = await micropulsosAPI.responder(token, respuestas);
      if (res.data.success) {
        toast({
          title: '¡Respuestas enviadas!',
          description: 'Gracias por completar el micropulso.',
        });
        navigate('/micropulso/gracias'); // Redirigir a una página de agradecimiento
      } else {
        setError(res.data.error?.message || 'Error al enviar las respuestas.');
        toast({
          title: 'Error al enviar',
          description: res.data.error?.message || 'Hubo un problema al procesar tus respuestas.',
          variant: 'destructive',
        });
      }
    } catch (err) {
      setError(err.message || 'Error de conexión al enviar las respuestas.');
      toast({
        title: 'Error de conexión',
        description: 'No se pudo conectar con el servidor para enviar las respuestas.',
        variant: 'destructive',
      });
    } finally {
      setEnviando(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center p-4">
        <Skeleton className="h-8 w-64 mb-6" />
        {[1, 2, 3].map(i => (
          <div key={i} className="bg-white p-6 rounded-lg shadow-md w-full max-w-xl mb-4">
            <Skeleton className="h-5 w-3/4 mb-3" />
            <div className="flex items-center space-x-4">
              <Skeleton className="h-6 w-16" />
              <Skeleton className="h-6 w-16" />
              <Skeleton className="h-6 w-16" />
              <Skeleton className="h-6 w-16" />
              <Skeleton className="h-6 w-16" />
            </div>
          </div>
        ))}
        <Skeleton className="h-10 w-48 mt-4" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4 text-center">
        <div className="bg-white p-6 rounded-lg shadow-md max-w-md">
          <h1 className="text-xl font-bold text-red-600 mb-3">Error</h1>
          <p className="text-gray-700">{error}</p>
          <Button onClick={() => navigate('/')} className="mt-4">Volver al inicio</Button>
        </div>
      </div>
    );
  }

  if (!preguntas.length) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4 text-center">
        <div className="bg-white p-6 rounded-lg shadow-md max-w-md">
          <h1 className="text-xl font-bold text-gray-800 mb-3">Micropulso no disponible</h1>
          <p className="text-gray-700">No hay preguntas para este micropulso o ya ha sido completado.</p>
          <Button onClick={() => navigate('/')} className="mt-4">Volver al inicio</Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col items-center p-4">
      <div className="bg-white p-6 rounded-lg shadow-md w-full max-w-2xl mt-8">
        <h1 className="text-2xl font-bold text-center mb-2 text-voxmi-700">Micropulso VoxMi</h1>
        {micropulsoInfo && (
          <p className="text-sm text-gray-500 text-center mb-6">
            {micropulsoInfo.titulo || 'Encuesta de Seguimiento'} - Fecha límite: {micropulsoInfo.fecha_limite || 'N/A'}
          </p>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {preguntas.map((pregunta, index) => (
            <div key={pregunta.codigo} className="border-b pb-4 last:border-b-0 last:pb-0">
              <p className="text-sm font-medium text-gray-800 mb-3">
                {index + 1}. {pregunta.pregunta}
              </p>
              <RadioGroup
                onValueChange={(value) => handleRespuestaChange(pregunta.codigo, value)}
                value={String(respuestas[pregunta.codigo])}
                className="flex flex-col space-y-2 sm:flex-row sm:space-y-0 sm:space-x-6"
              >
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="1" id={`${pregunta.codigo}-1`} />
                  <Label htmlFor={`${pregunta.codigo}-1`} className="text-sm text-gray-600">Nunca</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="2" id={`${pregunta.codigo}-2`} />
                  <Label htmlFor={`${pregunta.codigo}-2`} className="text-sm text-gray-600">Casi nunca</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="3" id={`${pregunta.codigo}-3`} />
                  <Label htmlFor={`${pregunta.codigo}-3`} className="text-sm text-gray-600">A veces</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="4" id={`${pregunta.codigo}-4`} />
                  <Label htmlFor={`${pregunta.codigo}-4`} className="text-sm text-gray-600">Frecuentemente</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="5" id={`${pregunta.codigo}-5`} />
                  <Label htmlFor={`${pregunta.codigo}-5`} className="text-sm text-gray-600">Siempre</Label>
                </div>
              </RadioGroup>
            </div>
          ))}

          <Button
            type="submit"
            disabled={enviando || loading}
            className="w-full bg-voxmi-700 text-white py-2 rounded-lg hover:bg-voxmi-600 disabled:opacity-50"
          >
            {enviando ? 'Enviando respuestas...' : 'Enviar respuestas'}
          </Button>
        </form>
      </div>
      <div className="text-xs text-gray-400 mt-6 text-center">
        Tu privacidad es importante para nosotros. Tus respuestas son anónimas.
      </div>
    </div>
  );
}
