from process_data import load_pkl_to_dataframe, apply_column_mapping
from colomn_mapping import COLUMN_MAPPINGS
from db_utils import insert_data, create_distributed_table

# Define files and database table mappings, order important, need to be strictly followed.
FILES_TO_TABLES = { 
    "teams.pkl": {"table": "Teams", "mapping": "teams", "sharding_key": "TeamNameShort"},
    "players.pkl": {"table": "Players", "mapping": "players", "sharding_key": "PlayerID" },  
    "matches.pkl": {"table": "Matches", "mapping": "matches", "sharding_key": "MatchID"},
    "champions.pkl": {"table": "Champions", "mapping": "champions", "sharding_key": "ChampionName"},
    "playerstats.pkl": {"table": "PlayerStats", "mapping": "playerstats", "sharding_key": "MatchID"},
    "teamhistory.pkl": {"table": "TeamHistory", "mapping": "teamhistory",  "sharding_key": "PlayerID"}
}

def process_and_insert():
    """Main function to process pkl files and insert into database."""
    for file_name, config in FILES_TO_TABLES.items():
        print(f"\nProcessing {file_name}...")
        file_path = f"../data/{file_name}"
        
        # Load data
        df = load_pkl_to_dataframe(file_path)
        if df is None:
            continue

        # Apply column mapping
        column_mapping = COLUMN_MAPPINGS[config["mapping"]]
        df = apply_column_mapping(df, column_mapping)

        # Insert into database
        table_name = config["table"]
        sharding_key = config["sharding_key"]
        
        # Convert table to distributed if not already done
        create_distributed_table(table_name, sharding_key)
        
        insert_data(df, table_name, columns=list(column_mapping.values()), sharding_key=sharding_key)

if __name__ == "__main__":
    process_and_insert()
