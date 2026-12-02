# LOLShardDB

A local demo of PostgreSQL sharding with Citus, using League of Legends esports data. It
starts a coordinator and worker, loads data snapshots, and demonstrates how two tables can
join on a shared distribution key.

## Set up the demo

Use Docker, Git LFS, Bash, PostgreSQL client tools (`psql` and `pg_isready`), and Python 3.12.
Run these commands from the repository root.

```bash
git lfs install --local
git lfs pull

python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'pandas==2.2.3' 'psycopg2-binary==2.9.10'
```

Run the database setup in an isolated local environment. The cluster script uses trust
authentication and recreates containers named `citus_coordinator` and `citus_worker_1`.
The import script drops and recreates the demo tables in the `lol` database.

```bash
cd scripts
./init_citus.sh
```

Citus registers workers per database. Create `lol` on both nodes and register the worker
again from that database before loading the schema.

```bash
for node in citus_coordinator citus_worker_1; do
  docker exec "$node" createdb -U postgres lol
  docker exec "$node" psql -U postgres -d lol -v ON_ERROR_STOP=1 \
    -c 'CREATE EXTENSION IF NOT EXISTS citus;'
done

docker exec citus_coordinator psql -U postgres -d lol -v ON_ERROR_STOP=1 \
  -c "SELECT citus_set_coordinator_host('citus_coordinator', 5432); SELECT citus_add_node('citus_worker_1', 5432);"

./run_data_pipeline.sh
./test.sh
```

The importer can report that a table is already distributed because the schema configures
distribution before loading the data. Check the row counts reported by the query runner.

The import skips missing files. The checked-in snapshots omit `playerstats.pkl`, so
the `playerstats` table stays empty until you generate and import that snapshot.
The data collection notebook contains the Leaguepedia queries. [Data collection notebook](src/fetch_data.ipynb)

## Inspect table placement

Connect to `lol` on the coordinator.

```bash
psql -h localhost -U postgres -d lol
```

```sql
SELECT table_name, distribution_column, colocation_id
FROM citus_tables
ORDER BY table_name;

SELECT m.matchid, m.date, p.playerid, p.kills
FROM matches AS m
JOIN playerstats AS p USING (matchid)
WHERE p.kills > 5
LIMIT 10;
```

`matches` and `playerstats` both use `matchid` as the distribution key. Compare their
`colocation_id` values to see that the two tables share a placement group. More queries
are available in [`test/sample.sql`](test/sample.sql).

## Repository layout

| Path | Contents |
| --- | --- |
| [`config/schema.sql`](config/schema.sql) | Table definitions and Citus distribution keys |
| [`data/`](data/) | Pickle snapshots tracked with Git LFS |
| [`scripts/`](scripts/) | Cluster setup, import, and query runner |
| [`src/`](src/) | Data preparation and loading |

## License

The demo code is licensed under the [MIT License](https://opensource.org/license/mit).
The data snapshots are included for educational demonstration.
