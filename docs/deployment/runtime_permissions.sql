REVOKE ALL ON ALL TABLES IN SCHEMA datasleuth FROM PUBLIC, anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA datasleuth FROM PUBLIC, anon, authenticated;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA datasleuth TO datasleuth_runtime;

DO $$
DECLARE table_name text;
BEGIN
  FOR table_name IN SELECT tablename FROM pg_tables WHERE schemaname = 'datasleuth' LOOP
    EXECUTE format('ALTER TABLE datasleuth.%I ENABLE ROW LEVEL SECURITY', table_name);
    IF table_name LIKE 'datasets_%' THEN
      EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON datasleuth.%I TO datasleuth_runtime', table_name);
      EXECUTE format('CREATE POLICY backend_only ON datasleuth.%I TO datasleuth_runtime USING (true) WITH CHECK (true)', table_name);
    END IF;
  END LOOP;
END $$;

ALTER ROLE datasleuth_migrator NOLOGIN;
