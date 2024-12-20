#!/usr/bin/env bash

# Exit on error
set -e

# Variables for PostgreSQL connection
DB_HOST="localhost"           # Host where PostgreSQL is running
DB_USER="postgres"            # PostgreSQL username
DB_NAME="lol"                 # Target database name
SQL_FILE="../test/sample.sql" # Path to the SQL file to run

# Array of PostgreSQL ports to check
DB_PORTS=("5432" "5433")

# Check if the SQL file exists
if [ ! -f "$SQL_FILE" ]; then
    echo "Error: SQL file '$SQL_FILE' does not exist."
    exit 1
fi

# Function to run SQL script on a specific port
run_sql_script() {
    local port=$1
    echo "Running SQL script: $SQL_FILE on database: $DB_NAME at port: $port"
    psql -h "$DB_HOST" -p "$port" -U "$DB_USER" -d "$DB_NAME" -f "$SQL_FILE"

    if [ $? -eq 0 ]; then
        echo "SQL script executed successfully on port $port!"
    else
        echo "Error running SQL script on port $port."
        exit 1
    fi
}

# Loop through the ports and execute the SQL script
for port in "${DB_PORTS[@]}"; do
    echo "Checking database connection on port $port..."
    if pg_isready -h "$DB_HOST" -p "$port" -U "$DB_USER" > /dev/null 2>&1; then
        echo "Database is ready on port $port. Executing script..."
        run_sql_script "$port"
    else
        echo "Error: Database not reachable on port $port. Skipping..."
    fi
done

echo "All SQL scripts executed successfully!"
