-- Exécuter avec psql -X -d dpe en tant qu'administrateur du cluster dédié.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL search_path = pg_catalog;

DO $check$
BEGIN
    IF current_database() <> 'dpe' THEN
        RAISE EXCEPTION 'Base attendue : dpe. Base courante : %', current_database();
    END IF;
END;
$check$;

CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA public;

-- Ne jamais modifier les mots de passe lors d'une nouvelle exécution.
-- Les noms sont réservés au projet sur ce cluster.
DO $roles$
DECLARE
    r text;
BEGIN
    FOREACH r IN ARRAY ARRAY['dpe_owner', 'dpe_pipeline', 'dpe_api'] LOOP
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = r) THEN
            IF r = 'dpe_owner' THEN
                CREATE ROLE dpe_owner NOLOGIN;
            ELSE
                EXECUTE format('CREATE ROLE %I LOGIN', r);
            END IF;
        ELSIF EXISTS (
            SELECT FROM pg_roles
            WHERE rolname = r AND (
                rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication
                OR rolbypassrls OR rolcanlogin <> (r <> 'dpe_owner')
                OR oid IN (SELECT member FROM pg_auth_members)
            )
        ) THEN
            RAISE EXCEPTION 'Rôle existant incompatible : %', r;
        END IF;
    END LOOP;
END;
$roles$;

CREATE SCHEMA IF NOT EXISTS dpe AUTHORIZATION dpe_owner;
CREATE SCHEMA IF NOT EXISTS api AUTHORIZATION dpe_owner;

DO $owners$
BEGIN
    IF EXISTS (
        SELECT FROM pg_namespace
        WHERE nspname IN ('dpe', 'api') AND nspowner <> 'dpe_owner'::regrole
    ) THEN
        RAISE EXCEPTION 'Un schéma du projet appartient à un autre rôle';
    END IF;
    IF EXISTS (
        SELECT FROM pg_database
        WHERE datname = current_database()
          AND datdba IN ('dpe_api'::regrole, 'dpe_pipeline'::regrole)
    ) THEN
        RAISE EXCEPTION 'Un compte applicatif est propriétaire de la base';
    END IF;
END;
$owners$;

REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO dpe_owner, dpe_pipeline, dpe_api;
GRANT CONNECT ON DATABASE dpe TO dpe_pipeline, dpe_api;

REVOKE ALL ON SCHEMA dpe, api FROM PUBLIC, dpe_pipeline, dpe_api;
GRANT USAGE ON SCHEMA dpe TO dpe_pipeline;
GRANT USAGE ON SCHEMA api TO dpe_api;

-- Le pipeline écrit les données. Le compte FastAPI lit les vues publiées.
REVOKE ALL ON ALL TABLES IN SCHEMA dpe, api FROM PUBLIC, dpe_pipeline, dpe_api;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA dpe, api FROM PUBLIC, dpe_pipeline, dpe_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA dpe TO dpe_pipeline;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA dpe TO dpe_pipeline;
GRANT SELECT ON ALL TABLES IN SCHEMA api TO dpe_api;

-- Les migrations doivent faire SET ROLE dpe_owner avant tout CREATE.
ALTER DEFAULT PRIVILEGES FOR ROLE dpe_owner IN SCHEMA dpe
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO dpe_pipeline;
ALTER DEFAULT PRIVILEGES FOR ROLE dpe_owner IN SCHEMA dpe
    GRANT USAGE ON SEQUENCES TO dpe_pipeline;
ALTER DEFAULT PRIVILEGES FOR ROLE dpe_owner IN SCHEMA api
    GRANT SELECT ON TABLES TO dpe_api;

COMMIT;
