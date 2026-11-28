import os
import sqlite3
import pandas as pd
from tqdm import tqdm

# Define default database path and target languages
default_dbpath = "agent_skills_release.db"
target_languages = ("c++", "cpp", "python", "py", "rust", "javascript", "js")

# Loop until a valid database file path is provided
while True:
    user_input = (
        input(f"Enter path to agent_skills_release.db (copy as path) (press Enter for default '{default_dbpath}'): ")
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

# Dynamically generate safe placeholders for the tuple
placeholders = ','.join(['?'] * len(target_languages))

# Query filtering by target languages and primary deduplication
query = f"""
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
WHERE LOWER(r.language) IN ({placeholders})
  AND a.dedup_primary = 1;
"""

print("Extracting records from database...")

# Read in chunks with a progress bar
chunk_size = 5000
chunks = []

# Using tqdm to monitor chunked SQL retrieval
for chunk in tqdm(pd.read_sql_query(query, conn, params=target_languages, chunksize=chunk_size), desc="Loading Chunks"):
    chunks.append(chunk)

# Combine all chunks into a single DataFrame
df = pd.concat(chunks, ignore_index=True)
conn.close()

# Print extraction stats and language breakdown
print(f"\nTotal primary skills extracted: {len(df)}")
print("\nBreakdown by language:")
print(df['language'].value_counts(dropna=False))

# Create the 'data' directory if it doesn't exist
os.makedirs("data", exist_ok=True)

# Save output
output_file = "data/extracted_skills_sample.csv"
df.to_csv(output_file, index=False)
print(f"\nSaved output to {output_file}")
