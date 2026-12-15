-- Aucun objet de test ne subsiste après la transaction.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL search_path = pg_catalog, public;

SET LOCAL ROLE dpe_owner;
CREATE TABLE dpe._test_site_annee (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    annee integer NOT NULL,
    kwh_mesure numeric NOT NULL,
    position public.geometry(Point, 4326) NOT NULL
);
CREATE VIEW api._test_territoires AS
    SELECT annee, kwh_mesure, public.ST_SRID(position) AS srid
    FROM dpe._test_site_annee;

SET LOCAL ROLE dpe_pipeline;
INSERT INTO dpe._test_site_annee (annee, kwh_mesure, position)
VALUES (2025, 2100, public.ST_SetSRID(public.ST_MakePoint(1.44, 43.60), 4326));
UPDATE dpe._test_site_annee SET kwh_mesure = 2200 WHERE annee = 2025;

DO $pipeline$
BEGIN
    IF has_schema_privilege('dpe', 'CREATE') OR has_schema_privilege('api', 'CREATE')
       OR has_schema_privilege('public', 'CREATE') THEN
        RAISE EXCEPTION 'Le pipeline peut modifier la structure';
    END IF;
    IF NOT has_sequence_privilege('dpe._test_site_annee_id_seq', 'USAGE') THEN
        RAISE EXCEPTION 'Le pipeline ne peut pas utiliser la séquence';
    END IF;
END;
$pipeline$;

SET LOCAL ROLE dpe_api;
DO $audit$
BEGIN
    IF (SELECT count(*) FROM api._test_territoires
        WHERE srid = 4326 AND kwh_mesure = 2200 AND annee = 2025) <> 1 THEN
        RAISE EXCEPTION 'Résultat inattendu dans la vue';
    END IF;
    IF has_schema_privilege('dpe', 'USAGE') OR has_schema_privilege('api', 'CREATE')
       OR has_schema_privilege('public', 'CREATE') THEN
        RAISE EXCEPTION 'Privilèges de schéma excessifs pour FastAPI';
    END IF;
    BEGIN
        PERFORM 1 FROM dpe._test_site_annee;
        RAISE EXCEPTION 'FastAPI a pu lire la table interne';
    EXCEPTION WHEN insufficient_privilege THEN
        NULL;
    END;
    BEGIN
        UPDATE api._test_territoires SET kwh_mesure = 0;
        RAISE EXCEPTION 'FastAPI a pu modifier la vue';
    EXCEPTION WHEN insufficient_privilege THEN
        NULL;
    END;
END;
$audit$;

SET LOCAL ROLE dpe_pipeline;
DELETE FROM dpe._test_site_annee WHERE annee = 2025;
ROLLBACK;
\echo 'OK - PostGIS et accès du pipeline et de FastAPI vérifiés.'
