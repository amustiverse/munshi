import os
import pandas as pd
from sqlalchemy import create_engine, inspect
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

# Automatically detect all tables in the database
inspector = inspect(engine)
tables = inspector.get_table_names()

if not tables:
    print("No tables found in the database.")
else:
    print(f"Found {len(tables)} tables: {', '.join(tables)}")
    
    # Loop through each table and export it
    for table_name in tables:
        print(f"Downloading {table_name}...")
        df = pd.read_sql(f"SELECT * FROM {table_name}", engine)
        
        filename = f"{table_name}_export.csv"
        df.to_csv(filename, index=False)
        print(f"  -> Saved {filename}")

print("\nAll exports complete!")