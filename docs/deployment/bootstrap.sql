CREATE ROLE datasleuth_migrator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
CREATE ROLE datasleuth_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
GRANT datasleuth_migrator TO postgres;
CREATE SCHEMA datasleuth AUTHORIZATION datasleuth_migrator;
REVOKE ALL ON SCHEMA datasleuth FROM PUBLIC, anon, authenticated;
GRANT USAGE ON SCHEMA datasleuth TO datasleuth_runtime;
ALTER ROLE datasleuth_migrator SET search_path = datasleuth, pg_catalog;
ALTER ROLE datasleuth_runtime SET search_path = datasleuth, pg_catalog;
ALTER ROLE datasleuth_runtime SET statement_timeout = '30s';
ALTER ROLE datasleuth_runtime SET idle_in_transaction_session_timeout = '30s';

DO $$
DECLARE role_name text;
DECLARE password_value text;
BEGIN
  FOREACH role_name IN ARRAY ARRAY['datasleuth_migrator', 'datasleuth_runtime'] LOOP
    password_value := gen_random_uuid()::text || gen_random_uuid()::text;
    PERFORM vault.create_secret(password_value, role_name || '_password');
    EXECUTE format('ALTER ROLE %I PASSWORD %L', role_name, password_value);
  END LOOP;
END $$;
