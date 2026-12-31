CREATE TABLE IF NOT EXISTS public.clasificaciones_jobicy (
    enlace TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    clasificacion TEXT NOT NULL
        CHECK (clasificacion IN ('backend_java', 'otro_perfil', 'dudosa')),
    motivo TEXT NOT NULL
);