from ..connections import connections as conn
import requests
import json
import boto3
from io import BytesIO

# boto3 client for MinIO
s3 = conn.boto_3_client()

# First 151 Pokémon
poke_ids = 151
bucket_name = "raw"

for pokemon_id in range(1, poke_ids + 1):
    pokemon = str(pokemon_id)
    pokemon_data = conn.get_pokemon_data(pokemon)
    pokemon_name = pokemon_data.get("name")

    json_bytes = json.dumps(pokemon_data, indent=2).encode("utf-8")
    object_key = f"pokemon/{pokemon_name}.json" 

    s3.put_object(
        Bucket=bucket_name,
        Key=object_key,
        Body=json_bytes,
        ContentType="application/json"
    )

    print(f"Uploaded file to s3://{bucket_name}/{object_key}")
