import psycopg2
from hashlib import md5
import pandas as pd

# Define database configurations for multiple instances
# DB_CONFIGS = {
#     "db_5432": {"dbname": "lol", "user": "postgres", "password": "", "host": "localhost", "port": 5432},
#     "db_5433": {"dbname": "lol", "user": "postgres", "password": "", "host": "localhost", "port": 5433}
# }

def get_db_connection():
    """Establish and return a PostgreSQL connection to the Citus coordinator node."""
    try:
        conn = psycopg2.connect(
            dbname="lol",
            user="postgres",
            password="",  # Use your Citus password
            host="localhost",  # Citus coordinator runs locally
            port=5432          # Default port
        )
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
    Insert data into the specified table in a Citus database.
    Args:
        df: Processed DataFrame ready for insertion.
        table_name: Target table in the database.
        columns: Columns to insert into the database.
        sharding_key: The column used as the sharding key.
    """
    conn = get_db_connection()
    if not conn:
        return

    cursor = conn.cursor()
    placeholders = ", ".join(["%s"] * len(columns))
    insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders}) ON CONFLICT DO NOTHING;"

    try:
        for _, row in df.iterrows():
            if pd.isnull(row[sharding_key]):
                print(f"Skipping row with null sharding key in {table_name}.")
                continue
            cursor.execute(insert_query, tuple(row[col] for col in columns))
        conn.commit()
        print(f"Data inserted successfully into {table_name}.")
    except Exception as e:
        print(f"Error inserting data into {table_name}: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()


def create_distributed_table(table_name, sharding_key):
    """
    Convert a table into a distributed table in Citus.
    Args:
        table_name (str): Name of the table.
        sharding_key (str): The column to use for sharding.
    """
    conn = get_db_connection()
    if not conn:
        return

    cursor = conn.cursor()
    try:
        query = f"SELECT create_distributed_table('{table_name}', '{sharding_key}');"
        cursor.execute(query)
        conn.commit()
        print(f"Table {table_name} has been distributed using '{sharding_key}' as the sharding key.")
    except Exception as e:
        print(f"Error distributing table {table_name}: {e}")
    finally:
        cursor.close()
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
