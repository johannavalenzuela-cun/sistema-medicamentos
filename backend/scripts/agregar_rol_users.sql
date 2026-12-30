-- Solo para quien ya tenia la base creada antes de los roles.
-- Agrega la columna role a la tabla users, sin borrar datos. Se puede ejecutar mas de una vez.
-- Ejecutar desde la carpeta backend, con la API apagada (la clave es health_app):
--   "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U health_app -d health_tracker -f scripts/agregar_rol_users.sql

ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(20) NOT NULL DEFAULT 'user';
ALTER TABLE users DROP CONSTRAINT IF EXISTS check_role;
ALTER TABLE users ADD CONSTRAINT check_role CHECK (role IN ('user', 'pro'));
CREATE INDEX IF NOT EXISTS ix_users_role ON users (role);
