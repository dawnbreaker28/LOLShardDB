#!/usr/bin/env bash

# Exit on error
set -e

# PostgreSQL connection variables
DB_HOST="localhost"
DB_PORT="5432"
DB_USER="postgres"
DB_NAME="lol"

# SQL file to create tables
SQL_FILE="../config/schema.sql"

# Initialize Citus Cluster and Create Database
echo "Initializing Citus cluster..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -tc "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'" | \
grep -q 1 || psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -c "CREATE DATABASE $DB_NAME"

# Enable Citus extension in the database
echo "Enabling Citus extension in the database..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "CREATE EXTENSION IF NOT EXISTS citus;"

# Run SQL script to create tables
echo "Creating distributed tables..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -f "$SQL_FILE"

# Run data import pipeline
echo "Running data import pipeline..."
cd ../src/
python main.py

echo "Data pipeline executed successfully!"