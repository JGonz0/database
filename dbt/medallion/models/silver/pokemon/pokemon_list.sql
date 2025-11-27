{{ config(
    materialized='table',
    schema='silver',
    pre_hook=[
            "INSTALL httpfs;",
            "LOAD httpfs;",
            "SET s3_endpoint='{{ env_var(\"MINIO_ENDPOINT_URL_EXTERNAL\") }}';",
            "SET s3_use_ssl=false;",
            "SET s3_access_key_id='{{ env_var(\"MINIO_ACCESS_KEY_ID\") }}';",
            "SET s3_secret_access_key='{{ env_var(\"MINIO_SECRET_ACCESS_KEY\") }}';",
        ]) }}

SELECT 
    * FROM read_parquet('s3://verified/verified/pokemon/verified_pokemon_data.parquet')
ORDER BY id ASC