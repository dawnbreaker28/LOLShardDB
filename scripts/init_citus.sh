#!/bin/bash
# Initialize the Citus cluster with coordinator and worker nodes on a shared network.

set -e  # Exit on error

# Create a custom Docker network
echo "Creating Docker network for Citus..."
docker network create citus-network || true

# Clean up existing containers
echo "Cleaning up any existing Citus containers..."
docker rm -f citus_coordinator citus_worker_1 || true

# Start the Citus Coordinator Node
echo "Starting Citus Coordinator Node..."
docker run -d \
  --name citus_coordinator \
  --platform linux/amd64 \
  --network citus-network \
  -p 5432:5432 \
  -e POSTGRES_HOST_AUTH_METHOD=trust \
  citusdata/citus

echo "Waiting for Citus Coordinator to initialize..."
sleep 10

# Start the Citus Worker Node
echo "Starting Citus Worker Node..."
docker run -d \
  --name citus_worker_1 \
  --platform linux/amd64 \
  --network citus-network \
  -e POSTGRES_HOST_AUTH_METHOD=trust \
  citusdata/citus

# Wait until the worker node PostgreSQL server is ready
echo "Waiting for Citus Worker Node to be ready..."
until docker exec -i citus_worker_1 pg_isready -U postgres > /dev/null 2>&1; do
    sleep 2
    echo "Waiting for worker node..."
done

# Add the worker node using its container name
echo "Registering Worker Node with the Coordinator..."
docker exec -i citus_coordinator psql -U postgres -c "SELECT * FROM master_add_node('citus_worker_1', 5432);"

echo "Citus cluster has been successfully initialized!"
