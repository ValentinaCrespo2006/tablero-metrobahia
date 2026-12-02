BEGIN;
DO $$
BEGIN
    IF current_database() <> 'metrobahia' THEN
        RAISE EXCEPTION 'Seleccione la base de datos metrobahia';
    END IF;
END $$;

ALTER TABLE public.usuarios
    ADD COLUMN IF NOT EXISTS activo boolean NOT NULL DEFAULT true,
    ADD COLUMN IF NOT EXISTS fecha_creacion timestamptz NOT NULL DEFAULT now();

CREATE INDEX IF NOT EXISTS idx_validaciones_estacion_fecha
    ON public.validaciones (cod_estacion, fecha_hora);
CREATE INDEX IF NOT EXISTS idx_despachos_ruta_fecha
    ON public.despachos (cod_ruta, fecha);
CREATE INDEX IF NOT EXISTS idx_despachos_franja_fecha
    ON public.despachos (franja, fecha);
CREATE INDEX IF NOT EXISTS idx_estaciones_ruta
    ON public.estaciones (ruta);
CREATE INDEX IF NOT EXISTS idx_cargas_fecha
    ON public.cargas (fecha_carga);
CREATE INDEX IF NOT EXISTS idx_rechazos_carga
    ON public.rechazos (id_carga);

ANALYZE public.validaciones;
ANALYZE public.despachos;
ANALYZE public.estaciones;
ANALYZE public.cargas;
ANALYZE public.rechazos;
ANALYZE public.usuarios;
COMMIT;
