BEGIN;
INSERT INTO public.oal (id, nombre, rut, tipo, created_at)
VALUES ('voxmi-oal', 'VoxMi', 'VOXMI-DEMO', 'mutual', CURRENT_TIMESTAMP::text)
ON CONFLICT (id) DO NOTHING;
INSERT INTO public.usuario (id, email, nombre, password_hash, rol_id, oal_id, activo, created_at, updated_at)
SELECT id::text, email, 'Administrador VoxMi', '!supabase-auth', 'rol_oal', 'voxmi-oal', 1, CURRENT_TIMESTAMP::text, CURRENT_TIMESTAMP::text
FROM auth.users WHERE id = 'a266250e-3783-4a39-9246-eb4dccff22f0'::uuid
ON CONFLICT (id) DO UPDATE SET rol_id = EXCLUDED.rol_id, oal_id = EXCLUDED.oal_id, activo = 1;
COMMIT;
SELECT id, email, rol_id FROM public.usuario WHERE id = 'a266250e-3783-4a39-9246-eb4dccff22f0';
