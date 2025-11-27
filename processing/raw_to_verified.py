from ..connections import connections as conn
import pandas as pd
import json

# Data verification, check for some data quality dimensions according to DAMA framework
# We would store the results in a log file or monitoring system in a real scenario, here we'll create a new dataframe
def data_quality_check(dataframe):
    dimensions = ["completeness", "uniqueness", "consistency"]

    DQ_dataframe = pd.DataFrame(columns=["id", "dimension", "status", "details"])

    # Completeness check
    for index, row in dataframe.iterrows():
        missing_fields = [col for col in dataframe.columns if pd.isnull(row[col])]
        if missing_fields:
            DQ_dataframe = DQ_dataframe._append({
                "id": row["id"],
                "dimension": "completeness",
                "status": "fail",
                "details": f"Missing fields: {', '.join(missing_fields)}"
            }, ignore_index=True)
        else:
            DQ_dataframe = DQ_dataframe._append({
                "id": row["id"],
                "dimension": "completeness",
                "status": "pass",
                "details": "All fields present"
            }, ignore_index=True)

    # Uniqueness check
    if dataframe['id'].duplicated().any():
        duplicated_ids = dataframe[dataframe['id'].duplicated()]['id'].tolist()
        for dup_id in duplicated_ids:
            DQ_dataframe = DQ_dataframe._append({
                "id": dup_id,
                "dimension": "uniqueness",
                "status": "fail",
                "details": "Duplicate ID found"
            }, ignore_index=True)
    else:
        for index, row in dataframe.iterrows():
            DQ_dataframe = DQ_dataframe._append({
                "id": row["id"],
                "dimension": "uniqueness",
                "status": "pass",
                "details": "ID is unique"
            }, ignore_index=True)

    # Consistency check (basic type checks)
    for index, row in dataframe.iterrows():
        inconsistent_fields = []
        if not isinstance(row["id"], int):
            inconsistent_fields._append("id")
        if not isinstance(row["name"], str):
            inconsistent_fields._append("name")
        if not isinstance(row["height"], int):
            inconsistent_fields._append("height")
        if not isinstance(row["weight"], int):
            inconsistent_fields._append("weight")
        if not isinstance(row["base_experience"], int):
            inconsistent_fields._append("base_experience")
        
        if inconsistent_fields:
            DQ_dataframe = DQ_dataframe._append({
                "id": row["id"],
                "dimension": "consistency",
                "status": "fail",
                "details": f"Inconsistent fields: {', '.join(inconsistent_fields)}"
            }, ignore_index=True)
        else:
            DQ_dataframe = DQ_dataframe._append({
                "id": row["id"],
                "dimension": "consistency",
                "status": "pass",
                "details": "All fields consistent"
            }, ignore_index=True)

    return DQ_dataframe

# Main processing logic
s3 = conn.boto_3_client()
print("Connected to S3.")

# Get list of files from raw bucket
list_files = conn.get_file_list_from_s3(s3=s3, bucket_name="raw", prefix="pokemon/")

for file_path in list_files:
    obj = s3.get_object(Bucket="raw", Key=file_path.replace("s3a://raw/", ""))
    data = obj['Body'].read()

    # Body data to Python DICT (no pandas)
    data_dict = json.loads(data)
    
    # Get only relevant fields and convert to DataFrame
    relevant_fields = ["id", "name", "height", "weight", "base_experience", "types", "abilities", "game_indices"]
    columns_to_dataframe = ["id", "name", "height", "weight", "base_experience", "type 1", "type 2", "ability 1", "ability 2", "ability hidden", "generation"]

    # Save columns to dataframe columns as list
    pokemon_data = [data_dict.get(columns_to_dataframe[0]),
                    data_dict.get(columns_to_dataframe[1]),
                    data_dict.get(columns_to_dataframe[2]),
                    data_dict.get(columns_to_dataframe[3]),
                    data_dict.get(columns_to_dataframe[4]),
                    data_dict.get("types")[0]["type"]["name"] if len(data_dict.get("types")) > 0 else None,
                    data_dict.get("types")[1]["type"]["name"] if len(data_dict.get("types")) > 1 else None,
                    data_dict.get("abilities")[0]["ability"]["name"] if len(data_dict.get("abilities")) > 0 else None,
                    data_dict.get("abilities")[1]["ability"]["name"] if len(data_dict.get("abilities")) > 1 else None,
                    data_dict.get("abilities")[2]["ability"]["name"] if len(data_dict.get("abilities")) > 2 else None,
                    data_dict.get("game_indices")[0]["version"]["name"] if len(data_dict.get("game_indices")) > 0 else None
                     ]
    
    # Create dataframe, otherwise append to existing dataframe
    if 'dataframe' not in locals():
        dataframe = pd.DataFrame([pokemon_data], columns=columns_to_dataframe)
    else:
        dataframe = pd.concat([dataframe, pd.DataFrame([pokemon_data], columns=columns_to_dataframe)], ignore_index=True)


# Dataframe ordered by id
dataframe = dataframe.sort_values(by="id").reset_index(drop=True)
DQ_dataframe = data_quality_check(dataframe)
print("Data and Data Quality Log prepared.")

# Save both dataframes as parquet files to verified bucket
print("Saving verified data and data quality log to S3...")
conn.upload_parquet_to_s3(dataframe, s3, "verified", "pokemon/verified_pokemon_data.parquet")
conn.upload_parquet_to_s3(DQ_dataframe, s3, "verified", "pokemon/data_quality_log.parquet")

print("Data processing and verification completed.")