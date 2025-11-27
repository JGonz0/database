import pandas as pd
from ..connections import connections as conn
import pyarrow.parquet as pq
import boto3
from io import BytesIO

if __name__ == "__main__":
    s3 = conn.boto_3_client()
    bucket_name = "verified"
    data_object_key = "pokemon/verified_pokemon_data.parquet"
    dq_log_object_key = "pokemon/data_quality_log.parquet"

    print("Reading verified Pokémon data from S3...")

    # Assume the data is stored in Parquet format
    verified_data = conn.read_verified_data_from_s3(s3, bucket_name, data_object_key)
    dq_log = conn.read_verified_data_from_s3(s3, bucket_name, dq_log_object_key)

    print(verified_data.head())