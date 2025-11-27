import duckdb

conn = duckdb.connect('./dbt/medallion/dev.duckdb')
result = conn.execute("SELECT * FROM silver.pokemon_list LIMIT 10;").df()
print(result)
conn.close()