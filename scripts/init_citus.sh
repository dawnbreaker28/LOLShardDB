#!/bin/bash
# Initialize the Citus cluster and start the Docker container.

set -e  # Exit on error

echo "Starting Citus Docker container..."
docker run -d \
  --name citus \
  -p 5432:5432 \
  -e POSTGRES_HOST_AUTH_METHOD=trust \
  --platform linux/amd64 \
  citusdata/citus

echo "Waiting for Citus to initialize..."
sleep 10

# Optional: Add worker nodes if needed
echo "Adding a worker node..."
docker exec -i citus psql -U postgres -c "SELECT * FROM master_add_node('localhost', 5432);"

echo "Citus cluster has been successfully initialized!"
