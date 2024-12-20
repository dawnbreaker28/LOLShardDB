# **LoL Pro League Distributed Database (Demo Project)**

This project builds a **distributed PostgreSQL database** using data from the **League of Legends (LoL) Pro League**. It demonstrates the concepts of **distributed database design using sharding** with the **Citus extension**. The project is intended **for demo purposes only**. High performance and production-level features are **not the goal** of this project.

---

## **Features**
- **Automated Citus setup** using shell scripts (`init_citus.sh`).  
- **Data processing and importing** automated via Python scripts (`run_data_pipeline.sh`).  
- **Distributed PostgreSQL setup** with Citus for sharding and distribution.  
- Demonstrates **co-located joins** for distributed tables.  
- Data from the **League of Legends Pro League** is used as an example.

---

## **Requirements**
- PostgreSQL 14 or higher  
- Citus extension installed and configured  
- Docker installed and running  
- Bash (Unix-like system)  
- Python 3.8 or higher (for data processing scripts)  
- Basic knowledge of PostgreSQL, sharding, and shell scripting  

---

## **Setup and Usage**

### 1. **Clone the Repository**
```bash
git clone <your-repo-url>
cd <your-project-directory>
```

---

### 2. **Set Permissions for Shell Scripts**
Ensure all `.sh` scripts in the `scripts` directory are executable:
```bash
chmod +x ./scripts/*.sh
cd scripts
```

---

### 3. **Initialize the Citus Cluster**
Run the `init_citus.sh` script to set up the Citus coordinator and worker nodes:
```bash
./init_citus.sh
```
This script will:
1. Start a Docker-based Citus cluster (coordinator and worker node).
2. Configure the Citus extension.
3. Register worker nodes for data distribution.

---

### 4. **Run the Data Pipeline**
Use the `run_data_pipeline.sh` script to process and load the League of Legends data into the distributed database:
```bash
./run_data_pipeline.sh
```
This script will:
1. Create and distribute tables across worker nodes.
2. Process the raw data files (e.g., `teams.pkl`, `players.pkl`).
3. Insert the data into the corresponding tables.

---

### 5. **Validate the Setup**
To ensure the tables have been distributed correctly and the data has been loaded:

1. Connect to the Citus coordinator using `psql`:
```bash
docker exec -it citus_coordinator psql -U postgres
```

2. Run the following queries to verify table distribution:
```sql
SELECT logicalrelid::regclass, distribution_column
FROM pg_dist_partition;

SELECT * FROM master_get_active_worker_nodes();
```

---

### 6. **Query the Distributed Tables**
You can now run queries against the distributed tables. For example:

- Perform a **co-located join** between `matches` and `playerstats`:
```sql
SELECT m.matchid, m.date, p.playerid, p.kills, p.deaths
FROM matches m
JOIN playerstats p ON m.matchid = p.matchid
WHERE p.kills > 5;
```

---

## **Common Errors and Troubleshooting**

1. **`ERROR: complex joins are only supported when all distributed tables are co-located`**  
   - Ensure both tables are distributed on the **same column**. Use:
     ```sql
     SELECT logicalrelid::regclass, distribution_column
     FROM pg_dist_partition;
     ```

3. **`ERROR: table "X" is already distributed`**  
   - Skip the `create_distributed_table` step if the table is already distributed.

---

## **Workflow Overview**
1. **Set up the Citus Cluster**: Use `init_citus.sh` to initialize coordinator and worker nodes.
2. **Process and Import Data**: Use `run_data_pipeline.sh` to create tables and load data.
3. **Verify Tables**: Confirm that tables are distributed across worker nodes.
4. **Query Data**: Run distributed queries and co-located joins on the cluster.

---

## **Notes**
- The project is intended for **demo purposes only**.  
- It does not aim for production-level performance or scalability.  
- Ensure Docker is installed and PostgreSQL services are configured correctly.

---

## **License**
This project is licensed under the MIT License.

---

## **Disclaimer**
This project is for educational and demonstration purposes only. The data and database architecture are not intended for commercial use.

