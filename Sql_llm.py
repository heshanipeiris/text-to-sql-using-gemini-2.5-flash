import sqlite3
import pandas as pd

# Connect to SQLite database
conn = sqlite3.connect("student.db")

df = pd.read_csv("students_dataset.csv")


# Remove leading/trailing spaces and newlines
for col in ['NAME', 'CLASS', 'SECTION']:
    df[col] = df[col].str.strip()

# Store data in SQLite table
df.to_sql("STUDENT", conn, if_exists="replace", index=False)

# Verify data
cursor = conn.cursor()
data = cursor.execute("SELECT * FROM STUDENT")

print("Inserted records:")
#for row in data:
    #print(row)

# Close connection
conn.close()