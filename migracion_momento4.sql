-- MetroBahia - Grupo 3

BEGIN;

ALTER TABLE public.validaciones
DROP CONSTRAINT validaciones_fecha_hora_check;

ALTER TABLE public.validaciones
ADD CONSTRAINT validaciones_fecha_hora_check
CHECK (
    fecha_hora >= TIMESTAMP '2025-11-01'
    AND fecha_hora < TIMESTAMP '2026-12-01'
);

ALTER TABLE public.despachos
DROP CONSTRAINT despachos_fecha_check;

ALTER TABLE public.despachos
ADD CONSTRAINT despachos_fecha_check
CHECK (
    fecha BETWEEN DATE '2025-11-01'
    AND DATE '2026-11-30'
);

COMMIT;
