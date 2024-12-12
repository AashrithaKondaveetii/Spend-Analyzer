from google.cloud import bigquery
from google.api_core.exceptions import NotFound
from google.cloud import storage


PROJECT_ID = "cloud-aashritk"
DATASET_ID = "receipts_dataset"
TABLE_ID = "receipts"
FULL_TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

BUCKET_NAME = "receipt-uploads-bucket"


def create_bigquery_dataset():
    client = bigquery.Client()
    try:
        client.get_dataset(DATASET_ID)
        print(f"Dataset {DATASET_ID} already exists.")
    except NotFound:
        dataset = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
        dataset.location = "US"
        client.create_dataset(dataset)
        print(f"Created dataset {DATASET_ID}.")

def create_bigquery_table():
    client = bigquery.Client()
    schema = [
        bigquery.SchemaField("id", "INTEGER"),
        bigquery.SchemaField("Merchant Name", "STRING"),
        bigquery.SchemaField("Transaction Date", "DATETIME"),
        bigquery.SchemaField("Number of Items", "INTEGER"),
        bigquery.SchemaField("Total", "FLOAT"),
        bigquery.SchemaField("Receipt URL", "STRING"),
    ]
    try:
        client.get_table(FULL_TABLE_ID)
        print(f"Table {FULL_TABLE_ID} already exists.")
    except NotFound:
        table = bigquery.Table(FULL_TABLE_ID, schema=schema)
        client.create_table(table)
        print(f"Created table {FULL_TABLE_ID}.")


def upload_to_bucket(file, destination_blob_name):
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_file(file)
    return blob.public_url
