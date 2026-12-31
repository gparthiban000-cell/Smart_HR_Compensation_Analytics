import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

load_dotenv(Path(__file__).with_name(".env"))

connection_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(connection_url)

# Get datasets folder location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets"

# CSV files and MySQL table names
files = {
    "department": "department.csv",
    "employee": "employee.csv",
    "salary": "salary.csv",
    "bonus": "bonus.csv",
    "performance": "performance.csv",
    "payroll": "payroll.csv"
}

# Import datasets into MySQL
try:

    for table_name, filename in files.items():

        file_path = DATA_DIR / filename

        print(f"\nReading {filename}...")

        df = pd.read_csv(file_path)

        print("Total records:", len(df))

        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=500
        )

        print(f"{table_name} imported successfully!")

    print("\nAll six datasets imported successfully!")

except Exception as e:

    print("\nImport Error:", e)

finally:
    engine.dispose()
