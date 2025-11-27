import boto3
import requests
import pandas as pd
from io import BytesIO
import json
import pyarrow.parquet as pq
from dotenv import load_dotenv
import os

vars = load_dotenv()

# boto3 client for MinIO
def boto_3_client():
    return boto3.client(
        "s3",
        endpoint_url=os.getenv("MINIO_ENDPOINT_URL"),
        aws_access_key_id=os.getenv("MINIO_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("MINIO_SECRET_ACCESS_KEY"),
        region_name=os.getenv("MINIO_REGION_NAME"),
        use_ssl=False,
        config=boto3.session.Config(signature_version="s3v4"),
    )

# Function to get list of files from S3 bucket
def get_file_list_from_s3(s3=None, bucket_name="raw", prefix="pokemon/"):
    response = s3.list_objects_v2(Bucket=bucket_name, Prefix=prefix)
    file_list = []
    for obj in response.get("Contents", []):
        file_list.append(f"s3a://{bucket_name}/{obj['Key']}")

    return file_list

# Function to upload dataframe as parquet to S3
def upload_parquet_to_s3(df, s3_client, bucket, key):
    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    buffer.seek(0)

    s3_client.put_object(
        Bucket=bucket,
        Key=key,
        Body=buffer.getvalue(),
        ContentType="application/octet-stream"
    )

# Function to save dataframe as JSON to S3
def save_dataframe_to_s3(dataframe, bucket_name, object_key, s3_client):
    json_bytes = dataframe.to_json(orient="records", indent=2).encode("utf-8")
    s3_client.put_object(
        Bucket=bucket_name,
        Key=object_key,
        Body=json_bytes,
        ContentType="application/json"
    )

# Function to get Pokémon data from PokeAPI
def get_pokemon_data(pokemon_name, base_url="https://pokeapi.co/api/v2/pokemon/"):
    response = requests.get(f"{base_url}{pokemon_name.lower()}")
    if response.status_code == 200:    # Successful response
        return response.json()
    else:
        return None

def read_verified_data_from_s3(s3_client, bucket_name, object_key):
    obj = s3_client.get_object(Bucket=bucket_name, Key=object_key)
    data = obj['Body'].read()
    buffer = BytesIO(data)
    dataframe = pd.read_parquet(buffer)
    return dataframe


if __name__ == "__main__":
    s3 = boto_3_client()
    print("S3 Client created:", s3)

