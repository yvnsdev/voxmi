-- Ejecutar después de 001_schema.sql, 002_admin.sql y 003_demo_data.sql.
-- Ejecutar el bloque DO completo desde SQL Editor.
-- Creación automática opcional: guardar en Vault los secretos siguientes:
--   voxmi_demo_auth_admin_key: clave service_role de este proyecto.
--   voxmi_demo_password: contraseña nueva y exclusiva para las cuentas demo.
-- Si ambos secretos existen, se crean las cuentas faltantes con la API Admin de Auth.
-- Sin secretos, se vinculan las cuentas que ya existen en Authentication.
-- No se modifica la contraseña ni el rol de ninguna cuenta ya existente.
DO $voxmi$
DECLARE
    perfil RECORD;
    admin_key TEXT;
    demo_password TEXT;
    result_status INTEGER;
    project_url CONSTANT TEXT := 'https://mdgrdscbohgchpfkgbxf.supabase.co';
BEGIN

CREATE TEMP TABLE voxmi_demo_profiles (
    email TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    rol TEXT NOT NULL,
    organizacion_id TEXT,
    oal_id TEXT
) ON COMMIT DROP;

INSERT INTO voxmi_demo_profiles VALUES
    ('oal@voxmi.cl', 'Administrador OAL demo', 'super_admin_oal', NULL, 'voxmi-oal'),
    ('gerente.a@voxmi.cl', 'Gerente empresa A', 'admin_empresa', 'aadc8505-fa4a-4749-aa9a-4406817cb670', NULL),
    ('gerente.b@voxmi.cl', 'Gerente empresa B', 'admin_empresa', '0cc27751-4678-4a20-a708-26805978c6bb', NULL),
    ('gerente.c@voxmi.cl', 'Gerente empresa C', 'admin_empresa', '31661ac5-48f2-4672-a38c-3229e4fc8a9d', NULL),
    ('gerente.d@voxmi.cl', 'Gerente empresa D', 'admin_empresa', 'bfe7e03e-0092-4d31-abcd-bfe69ad8f947', NULL),
    ('gerente.e@voxmi.cl', 'Gerente empresa E', 'admin_empresa', 'f38c2952-b6cb-4de9-8202-525014414a76', NULL),
    ('comite.a@voxmi.cl', 'Comité empresa A', 'comite_aplicacion', 'aadc8505-fa4a-4749-aa9a-4406817cb670', NULL),
    ('comite.b@voxmi.cl', 'Comité empresa B', 'comite_aplicacion', '0cc27751-4678-4a20-a708-26805978c6bb', NULL),
    ('comite.c@voxmi.cl', 'Comité empresa C', 'comite_aplicacion', '31661ac5-48f2-4672-a38c-3229e4fc8a9d', NULL),
    ('comite.d@voxmi.cl', 'Comité empresa D', 'comite_aplicacion', 'bfe7e03e-0092-4d31-abcd-bfe69ad8f947', NULL),
    ('comite.e@voxmi.cl', 'Comité empresa E', 'comite_aplicacion', 'f38c2952-b6cb-4de9-8202-525014414a76', NULL),
    ('trab_a_ofi_a_0@demo.cl', 'Trabajador demo A', 'trabajador', 'aadc8505-fa4a-4749-aa9a-4406817cb670', NULL),
    ('trab_b_cli_b_0@demo.cl', 'Trabajador demo B', 'trabajador', '0cc27751-4678-4a20-a708-26805978c6bb', NULL),
    ('trab_c_doc_c_0@demo.cl', 'Trabajador demo C', 'trabajador', '31661ac5-48f2-4672-a38c-3229e4fc8a9d', NULL),
    ('trab_d_tie_d_0@demo.cl', 'Trabajador demo D', 'trabajador', 'bfe7e03e-0092-4d31-abcd-bfe69ad8f947', NULL),
    ('trab_e_pla_e_0@demo.cl', 'Trabajador demo E', 'trabajador', 'f38c2952-b6cb-4de9-8202-525014414a76', NULL);

-- Llamadas a la API oficial de Auth, usando secretos de Vault en el servidor.
IF to_regclass('vault.decrypted_secrets') IS NOT NULL THEN
    SELECT decrypted_secret INTO admin_key FROM vault.decrypted_secrets WHERE name = 'voxmi_demo_auth_admin_key';
    SELECT decrypted_secret INTO demo_password FROM vault.decrypted_secrets WHERE name = 'voxmi_demo_password';
END IF;

IF admin_key IS NOT NULL AND demo_password IS NOT NULL THEN
    CREATE EXTENSION IF NOT EXISTS http WITH SCHEMA extensions;
    FOR perfil IN
        SELECT m.* FROM voxmi_demo_profiles m
        WHERE NOT EXISTS (SELECT 1 FROM auth.users a WHERE lower(a.email) = m.email)
          AND (m.organizacion_id IS NULL OR EXISTS (SELECT 1 FROM public.organizacion o WHERE o.id = m.organizacion_id AND o.rut LIKE 'DEMO-VOXMI-%'))
          AND (m.oal_id IS NULL OR EXISTS (SELECT 1 FROM public.oal o WHERE o.id = m.oal_id))
    LOOP
        BEGIN
            SELECT status INTO result_status
            FROM extensions.http((
                'POST', project_url || '/auth/v1/admin/users',
                CASE WHEN admin_key LIKE 'sb_secret_%' THEN
                    ARRAY[extensions.http_header('apikey', admin_key)]
                ELSE
                    ARRAY[extensions.http_header('apikey', admin_key), extensions.http_header('Authorization', 'Bearer ' || admin_key)]
                END,
                'application/json',
                jsonb_build_object('email', perfil.email, 'password', demo_password,
                    'email_confirm', true, 'user_metadata', jsonb_build_object('nombre', perfil.nombre))::text
            )::extensions.http_request);
            IF result_status BETWEEN 200 AND 299 THEN
                RAISE NOTICE 'Auth creado: %', perfil.email;
            ELSE
                RAISE NOTICE 'Auth pendiente: % (HTTP %)', perfil.email, result_status;
            END IF;
        EXCEPTION WHEN OTHERS THEN
            RAISE NOTICE 'Auth pendiente: % (error de conexión)', perfil.email;
        END;
    END LOOP;
ELSE
    RAISE NOTICE 'Sin secretos de creación automática; se vincularán las cuentas Auth existentes.';
END IF;

INSERT INTO public.usuario (id, email, nombre, password_hash, rol_id, organizacion_id, oal_id, activo, created_at, updated_at)
SELECT a.id::text, a.email, m.nombre, '!supabase-auth', r.id, m.organizacion_id,
       m.oal_id, 1, CURRENT_TIMESTAMP::text, CURRENT_TIMESTAMP::text
FROM voxmi_demo_profiles m
JOIN auth.users a ON lower(a.email) = m.email AND a.email_confirmed_at IS NOT NULL
JOIN public.rol r ON r.nombre = m.rol
LEFT JOIN public.organizacion o ON o.id = m.organizacion_id
LEFT JOIN public.oal oa ON oa.id = m.oal_id
WHERE (m.organizacion_id IS NULL OR o.id IS NOT NULL)
  AND (m.oal_id IS NULL OR oa.id IS NOT NULL)
  AND (m.rol <> 'trabajador' OR EXISTS (
      SELECT 1 FROM public.trabajador t WHERE lower(t.email) = m.email
      AND t.organizacion_id = m.organizacion_id AND t.activo = 1
  ))
ON CONFLICT DO NOTHING;

-- Micropulso de prueba para las cuentas de trabajador vinculadas.
-- La programación es independiente del envío automático de correos.
INSERT INTO public.programacion_micropulso (
    id, config_id, mes, año, preguntas_seleccionadas, fecha_programada,
    fecha_cierre, estado, n_invitados, n_respuestas, created_at
)
SELECT 'demo-perfil-' || c.organizacion_id || '-' || to_char(CURRENT_DATE, 'YYYYMM'),
       c.id, EXTRACT(MONTH FROM CURRENT_DATE)::integer, EXTRACT(YEAR FROM CURRENT_DATE)::integer,
       (SELECT jsonb_agg(jsonb_build_object('id', b.id, 'codigo', b.codigo, 'dimension', b.dimension,
                   'pregunta', b.pregunta, 'protector', b.protector))::text
        FROM (SELECT * FROM public.banco_preguntas WHERE activo = 1 AND dimension IN ('CT', 'EM', 'VU') ORDER BY codigo LIMIT 6) b),
       to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS'),
       to_char((CURRENT_TIMESTAMP + INTERVAL '30 days') AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS'),
       'enviado', 1, 0, CURRENT_TIMESTAMP::text
FROM public.config_micropulso c
WHERE EXISTS (
    SELECT 1 FROM voxmi_demo_profiles m JOIN public.usuario u ON lower(u.email) = m.email
    JOIN public.rol r ON u.rol_id = r.id AND r.nombre = 'trabajador'
    WHERE m.rol = 'trabajador' AND m.organizacion_id = c.organizacion_id
      AND u.organizacion_id = c.organizacion_id AND u.activo = 1
)
AND c.activo = 0
AND EXISTS (SELECT 1 FROM public.banco_preguntas WHERE activo = 1 AND dimension IN ('CT', 'EM', 'VU'))
ON CONFLICT DO NOTHING;

INSERT INTO public.link_micropulso (id, programacion_id, trabajador_hash, token, fecha_vencimiento, usado, created_at)
SELECT 'demo-link-' || p.id || '-' || t.id, p.id, t.hash_id,
       gen_random_uuid()::text || gen_random_uuid()::text, p.fecha_cierre, 0, CURRENT_TIMESTAMP::text
FROM voxmi_demo_profiles m
JOIN public.usuario u ON lower(u.email) = m.email AND u.organizacion_id = m.organizacion_id AND u.activo = 1
JOIN public.rol r ON r.id = u.rol_id AND r.nombre = 'trabajador'
JOIN public.trabajador t ON lower(t.email) = m.email AND t.organizacion_id = m.organizacion_id AND t.activo = 1
JOIN public.programacion_micropulso p ON p.id = 'demo-perfil-' || m.organizacion_id || '-' || to_char(CURRENT_DATE, 'YYYYMM')
WHERE m.rol = 'trabajador'
ON CONFLICT DO NOTHING;

-- Resultado: confirma los perfiles vinculados e identifica las cuentas pendientes.
FOR perfil IN SELECT m.email, m.rol, m.nombre,
       CASE WHEN a.id IS NULL THEN 'Crear en Supabase Auth'
            WHEN a.email_confirmed_at IS NULL THEN 'Confirmar correo en Supabase Auth'
            WHEN u.id IS NULL THEN 'Pendiente de vinculación'
            WHEN u.activo <> 1 OR u.rol_id <> r.id
                 OR u.organizacion_id IS DISTINCT FROM m.organizacion_id
                 OR u.oal_id IS DISTINCT FROM m.oal_id THEN 'Revisar perfil existente'
            ELSE 'Listo para iniciar sesión' END AS estado
FROM voxmi_demo_profiles m
LEFT JOIN auth.users a ON lower(a.email) = m.email
LEFT JOIN public.usuario u ON u.id = a.id::text
LEFT JOIN public.rol r ON r.nombre = m.rol
ORDER BY m.rol, m.email
LOOP
    RAISE NOTICE '% | % | %', perfil.email, perfil.rol, perfil.estado;
END LOOP;
END;
$voxmi$;

-- Esta consulta se puede ejecutar por separado: usa las tablas permanentes.
SELECT u.email, r.nombre AS rol, u.nombre, o.razon_social AS empresa, u.activo
FROM public.usuario u
JOIN public.rol r ON r.id = u.rol_id
LEFT JOIN public.organizacion o ON o.id = u.organizacion_id
WHERE u.oal_id = 'voxmi-oal' OR o.rut LIKE 'DEMO-VOXMI-%'
ORDER BY r.nombre, u.email;
