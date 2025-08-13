-- Create database and user
CREATE DATABASE fleet_db;

-- Create user with password
CREATE USER fleet_user WITH PASSWORD 'password';

-- Grant privileges to the user
GRANT ALL PRIVILEGES ON DATABASE fleet_db TO fleet_user;

-- Connect to fleet_db
\c fleet_db;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "timescaledb";
