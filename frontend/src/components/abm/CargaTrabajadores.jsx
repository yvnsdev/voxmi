import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { trabajadoresAPI } from '@/lib/api';
import { QK } from '@/constants/queryKeys';
import { useToast } from '@/components/ui/use-toast';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { AlertCircle, CheckCircle } from 'lucide-react';
import { z } from 'zod'; // Para validación de esquema

// Esquema de validación para un trabajador individual
const trabajadorSchema = z.object({
  nombre: z.string().min(1, "El nombre es obligatorio"),
  email: z.string().email("Formato de email inválido").optional().or(z.literal('')),
  identificador_interno: z.string().optional().or(z.literal('')),
  // Agrega otros campos de trabajador según el modelo del backend
});

export function CargaTrabajadores({ organizacionId }) {
  const [tab, setTab] = useState('manual');
  const [nombre, setNombre] = useState('');
  const [email, setEmail] = useState('');
  const [identificadorInterno, setIdentificadorInterno] = useState('');
  const [csvFile, setCsvFile] = useState(null);
  const [csvPreview, setCsvPreview] = useState([]);
  const [csvError, setCsvError] = useState(null);
  const { toast } = useToast();
  const queryClient = useQueryClient();

  const createTrabajadorMutation = useMutation({
    mutationFn: (newTrabajador) => trabajadoresAPI.crear(newTrabajador),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QK.TRABAJADORES, organizacionId] });
      toast({ title: 'Trabajador agregado correctamente.' });
      setNombre('');
      setEmail('');
      setIdentificadorInterno('');
    },
    onError: (err) => {
      toast({
        title: 'Error al agregar trabajador',
        description: err.response?.data?.detail || err.message || 'Hubo un problema.',
        variant: 'destructive',
      });
    },
  });

  const bulkCreateTrabajadoresMutation = useMutation({
    mutationFn: (newTrabajadores) => trabajadoresAPI.crear(newTrabajadores), // Asume que la API puede tomar un array
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QK.TRABAJADORES, organizacionId] });
      toast({ title: 'Trabajadores cargados correctamente.' });
      setCsvFile(null);
      setCsvPreview([]);
      setCsvError(null);
    },
    onError: (err) => {
      toast({
        title: 'Error al cargar trabajadores CSV',
        description: err.response?.data?.detail || err.message || 'Hubo un problema.',
        variant: 'destructive',
      });
    },
  });

  const handleManualSubmit = (e) => {
    e.preventDefault();
    try {
      const trabajador = trabajadorSchema.parse({
        nombre,
        email,
        identificador_interno: identificadorInterno,
        organizacion_id: organizacionId, // Asegúrate de incluir el orgId
      });
      createTrabajadorMutation.mutate(trabajador);
    } catch (error) {
      if (error instanceof z.ZodError) {
        toast({
          title: 'Error de validación',
          description: error.errors.map(e => e.message).join(', '),
          variant: 'destructive',
        });
      } else {
        toast({
          title: 'Error',
          description: error.message,
          variant: 'destructive',
        });
      }
    }
  };

  const handleCsvFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setCsvFile(file);
      setCsvError(null);
      const reader = new FileReader();
      reader.onload = (event) => {
        try {
          const text = event.target.result;
          const lines = text.split('\\n').filter(line => line.trim() !== '');
          if (lines.length === 0) {
            setCsvError('El archivo CSV está vacío.');
            setCsvPreview([]);
            return;
          }
          const headers = lines[0].split(',').map(h => h.trim());
          const data = lines.slice(1).map(line => {
            const values = line.split(',').map(v => v.trim());
            const row = {};
            headers.forEach((header, i) => {
              row[header] = values[i] || '';
            });
            // Añadir organizacion_id a cada fila
            row.organizacion_id = organizacionId;
            return row;
          });
          setCsvPreview(data);

          // Validar las filas del CSV con el esquema (opcional, puede ser pesado para archivos grandes)
          const validationErrors = data.map((item, index) => {
            try {
              trabajadorSchema.parse(item);
              return null;
            } catch (error) {
              return \`Fila \${index + 2}: \${error.errors.map(e => e.message).join(', ')}\`;
            }
          }).filter(Boolean);

          if (validationErrors.length > 0) {
            setCsvError(validationErrors.join('\\n'));
            setCsvPreview([]); // Limpiar preview si hay errores de validación
          }

        } catch (parseError) {
          setCsvError('Error al procesar el archivo CSV. Asegúrate de que sea válido.');
          setCsvPreview([]);
        }
      };
      reader.readAsText(file);
    } else {
      setCsvFile(null);
      setCsvPreview([]);
      setCsvError(null);
    }
  };

  const handleCsvUpload = () => {
    if (!csvFile || csvPreview.length === 0) {
      toast({
        title: 'Archivo CSV vacío o no seleccionado',
        description: 'Por favor, selecciona un archivo CSV con datos para cargar.',
        variant: 'destructive',
      });
      return;
    }
    bulkCreateTrabajadoresMutation.mutate(csvPreview);
  };

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Carga de Trabajadores</CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs value={tab} onValueChange={setTab} className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="manual">Carga Manual</TabsTrigger>
            <TabsTrigger value="csv">Carga CSV</TabsTrigger>
          </TabsList>

          <TabsContent value="manual" className="mt-4">
            <form onSubmit={handleManualSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="nombre">Nombre</Label>
                <Input
                  id="nombre"
                  value={nombre}
                  onChange={(e) => setNombre(e.target.value)}
                  placeholder="Nombre completo del trabajador"
                  disabled={createTrabajadorMutation.isPending}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="email">Email (opcional)</Label>
                <Input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="ejemplo@empresa.com"
                  disabled={createTrabajadorMutation.isPending}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="identificadorInterno">Identificador Interno (opcional)</Label>
                <Input
                  id="identificadorInterno"
                  value={identificadorInterno}
                  onChange={(e) => setIdentificadorInterno(e.target.value)}
                  placeholder="ID_EMPLEADO_001"
                  disabled={createTrabajadorMutation.isPending}
                />
              </div>
              <Button
                type="submit"
                className="w-full bg-voxmi-700 hover:bg-voxmi-600"
                disabled={createTrabajadorMutation.isPending}
              >
                {createTrabajadorMutation.isPending ? 'Guardando...' : 'Agregar Trabajador'}
              </Button>
            </form>
          </TabsContent>

          <TabsContent value="csv" className="mt-4">
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="csvFile">Archivo CSV</Label>
                <Input
                  id="csvFile"
                  type="file"
                  accept=".csv"
                  onChange={handleCsvFileChange}
                  disabled={bulkCreateTrabajadoresMutation.isPending}
                />
                <p className="text-xs text-gray-500">
                  Formato esperado: <code>nombre,email,identificador_interno</code>
                  <br />
                  Ejemplo: <code>Juan Pérez,juan.perez@empresa.com,EMP001</code>
                </p>
              </div>

              {csvError && (
                <div className="flex items-center gap-2 text-sm text-red-600 bg-red-50 p-3 rounded-md">
                  <AlertCircle size={16} />
                  <span>Error en CSV:</span>
                  <pre className="whitespace-pre-wrap text-xs">{csvError}</pre>
                </div>
              )}

              {csvPreview.length > 0 && !csvError && (
                <div className="bg-green-50 text-green-700 p-3 rounded-md flex items-center gap-2">
                  <CheckCircle size={16} />
                  <span>{csvPreview.length} filas listas para cargar.</span>
                </div>
              )}

              <Button
                onClick={handleCsvUpload}
                className="w-full bg-voxmi-700 hover:bg-voxmi-600"
                disabled={!csvFile || csvPreview.length === 0 || bulkCreateTrabajadoresMutation.isPending}
              >
                {bulkCreateTrabajadoresMutation.isPending ? 'Cargando CSV...' : 'Cargar Trabajadores desde CSV'}
              </Button>
            </div>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
