
import sqlite3
import os

db_path = os.path.abspath("recruitflow.db")

if not os.path.exists(db_path):
    print("❌ recruitflow.db not found at", db_path)
    print("Run the backend server once to create it!")
    exit()

print("✅ Database found at:", db_path)
print("\n--- Connecting to database ---")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("\nTables in the database:")
for table in tables:
    table_name = table[0]
    print(f"\n--- {table_name} ---")
    
    # Show table schema
    cursor.execute(f"PRAGMA table_info({table_name});")
    print("Schema:")
    for col in cursor.fetchall():
        print(f"  {col[1]} ({col[2]})")
    
    # Show row count
    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
    row_count = cursor.fetchone()[0]
    print(f"Rows: {row_count}")
    
    if row_count > 0:
        # Show first 3 rows
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
        print("\nFirst 3 rows:")
        for row in cursor.fetchall():
            print(row)

conn.close()
print("\n✅ Done viewing database!")
