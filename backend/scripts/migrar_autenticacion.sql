-- Solo para quien ya tenía la base creada antes del login.
-- Borra las tablas viejas (y sus datos) para que la API las cree de nuevo con dueño.
-- Ejecutar una sola vez, con la API apagada (la clave es health_app):
--   "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U health_app -d health_tracker -f scripts/migrar_autenticacion.sql

DROP TABLE IF EXISTS intake_logs, reminders, schedules, medications, appointments, user_profile CASCADE;
