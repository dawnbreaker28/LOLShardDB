import psycopg2
from hashlib import md5
import pandas as pd

# Define database configurations for multiple instances
DB_CONFIGS = {
    "db_5432": {"dbname": "lol", "user": "postgres", "password": "", "host": "localhost", "port": 5432},
    "db_5433": {"dbname": "lol", "user": "postgres", "password": "", "host": "localhost", "port": 5433}
}

def get_db_connection(db_config):
    """
    Establish and return a PostgreSQL database connection.
    Args:
        db_config: Dictionary with database configuration details.
    Returns:
        A PostgreSQL connection object.
    """
    try:
        conn = psycopg2.connect(**db_config)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def determine_shard(key_value):
    """
    Determine the target database shard based on a hashing function.
    Args:
        key_value: Value used for determining the shard (e.g., TeamName, MatchID).
    Returns:
        The target database configuration key ('db_5432' or 'db_5433').
    """
    hash_value = int(md5(key_value.encode()).hexdigest(), 16)
    return "db_5432" if hash_value % 2 else "db_5433"

def insert_data(df, table_name, columns, sharding_key):
    """
    Insert data into the specified table across multiple database instances using sharding logic.
    Args:
        df: Processed DataFrame ready for insertion.
        table_name: Target table in the database.
        columns: Columns to insert into the database.
        sharding_key: Column used for determining the target shard.
    """
    # Create connections to all database instances
    connections = {db: get_db_connection(DB_CONFIGS[db]) for db in DB_CONFIGS}
    cursors = {db: conn.cursor() for db, conn in connections.items() if conn}

    if not all(connections.values()):
        print("Failed to connect to all database instances. Exiting.")
        return

    try:
        # Prepare insertion query template
        placeholders = ", ".join(["%s"] * len(columns))
        insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders}) ON CONFLICT DO NOTHING;"

        # Insert rows based on sharding logic
        for _, row in df.iterrows():
            shard_key_value = str(row[sharding_key])
            target_shard = determine_shard(shard_key_value)  # Determine target database
            cursor = cursors[target_shard]
            cursor.execute(insert_query, tuple(row[col] for col in columns))

        # Commit transactions to all shards
        for conn in connections.values():
            conn.commit()
        print(f"Data inserted successfully into {table_name} across shards.")
    
    except Exception as e:
        print(f"Error inserting data into distributed shards: {e}")
        for conn in connections.values():
            conn.rollback()
    finally:
        # Close all cursors and connections
        for cursor in cursors.values():
            cursor.close()
        for conn in connections.values():
            conn.close()

# Main execution block
if __name__ == "__main__":
    # Example usage
    try:
        # Load sample DataFrame
        teams_df = pd.DataFrame({
            "TeamName": ["Team A", "Team B", "Team C"],
            "TeamNameShort": ["A", "B", "C"],
            "Region": ["Americas", "Europe", "Asia"]
        })

        # Insert data into 'teams' table
        insert_data(
            df=teams_df,
            table_name="teams",
            columns=["TeamName", "TeamNameShort", "Region"],
            sharding_key="TeamName"
        )
    except Exception as e:
        print(f"Error during data processing: {e}")
