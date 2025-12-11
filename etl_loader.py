import pandas as pd
from sqlalchemy import create_engine
import os          # <-- Make sure this line is here
import getpass
from urllib.parse import quote_plus

print("--- SCRIPT STARTING ---")

# --- Configuration Section ---


# 2. PostgreSQL Connection Details
# UPDATED LINE ➡️ Use your PostgreSQL username
DB_USER = 'postgres'     
DB_HOST = 'localhost'              
DB_PORT = '5432'                   
# UPDATED LINE ➡️ Use the name of your existing database
DB_NAME = 'MYDB'     

# This line asks you for the password when you run the script
DB_PASSWORD = 'Pradip@107'
ENCODED_PASSWORD = quote_plus(DB_PASSWORD)
print("--- CONFIGURATION CHECKED ---")

# Create the SQLAlchemy Connection String
POSTGRES_URL = f"postgresql://{DB_USER}:{ENCODED_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

print("--- CONNECTION ESTABLISHED ---")

# 1. Excel File Details
#)
try:
    EXCEL_FILE_PATH = os.path.join(os.getcwd(),'Demo_VAData.xlsx')
    df = pd.read_excel(EXCEL_FILE_PATH,sheet_name='IS_Audit')  # Or use an index, e.g., 0 for the first sheet
    print(f"Extracted {len(df)} rows.")
except Exception as e:
    print("❌ ERROR during Extraction Phase.")
    print(f"Details: {e}")  
    exit() # Stop if extraction fails

# UPDATED LINE ➡️ Change the sheet name to your actual sheet name
SHEET_NAME = 'IS_Audit'         
DB_TABLE_NAME = 'demo_records' 


# --- 3. LOAD Phase: Write Data to PostgreSQL ---
try:
    print(f"3. Starting Load to PostgreSQL table '{DB_TABLE_NAME}'...")
    
    # 1. Create the SQLAlchemy Engine
    engine = create_engine(POSTGRES_URL)
    
    # 2. Load the DataFrame to the database
    # if_exists='replace': Drops the table if it exists and creates a new one.
    # if_exists='append': Adds the data to the existing table.
    # index=False: Prevents Pandas from writing the DataFrame index as a column in the DB.
    df.to_sql(
        DB_TABLE_NAME, 
        con=engine, 
        if_exists='replace', 
        index=False,)
    print("✅ LOAD successful! Data has been transferred to PostgreSQL.")

except Exception as e:
    print(f"❌ ERROR during Load phase: {e}")
    print("Please check your DB credentials, DB name, and ensure PostgreSQL is running.")