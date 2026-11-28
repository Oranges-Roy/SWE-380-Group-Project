import os
import sqlite3
import pandas as pd

# Define default database path and target languages (change or expand as needed)
default_dbpath = "agent_skills_release.db"
target_languages = ("c++", "cpp", "python", "py", "rust", "javascript", "js", "java")

# Loop until a valid database file path is provided
while True:
  user_input = (
      input(
          f"Enter path to agent_skills_release.db (copy as path) (press"
          f" Enter for default '{default_dbpath}'): "
      )
      .strip()
      .strip("'\"")
  )
  dbpath = user_input if user_input else default_dbpath

  if os.path.isfile(dbpath):
    print(f"Connecting to database at: {dbpath}")
    break
  else:
    print(f"Error: File '{dbpath}' not found. Please enter a valid path.\n")

conn = sqlite3.connect(dbpath)

# Query with dynamic language tuple and primary deduplication
query = """
SELECT 
    a.repo_full_name,
    a.path,
    a.filename,
    a.name,
    a.file_sha,
    a.content,
    a.dedup_primary,
    r.language,
    r.stars
FROM artifacts a
JOIN repos r ON a.repo_full_name = r.full_name
WHERE LOWER(r.language) IN ?
  AND a.dedup_primary = 1;
"""

# Read query using parameters for safety and flexibility
df = pd.read_sql_query(query, conn, params=(target_languages,))
conn.close()

print(f"Total skills extracted: {len(df)}")

# Create the 'data' directory and save output
os.makedirs("data", exist_ok=True)
df.to_csv("data/extracted_skills_sample.csv", index=False)
print("Saved to data/extracted_skills_sample.csv")
