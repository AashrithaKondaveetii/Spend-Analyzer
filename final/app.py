from flask import Flask, render_template, request, redirect, url_for
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
from datetime import datetime, date
import matplotlib.pyplot as plt
from io import BytesIO
from dotenv import load_dotenv
from google.cloud import bigquery, storage
from models import create_bigquery_dataset, create_bigquery_table, insert_into_bigquery, upload_to_bucket, BUCKET_NAME,PROJECT_ID, DATASET_ID, TABLE_ID, FULL_TABLE_ID
import os

load_dotenv()

app = Flask(__name__)

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

endpoint = os.environ.get("AZURE_FORM_RECOGNIZER_ENDPOINT")
key = os.environ.get("AZURE_FORM_RECOGNIZER_KEY")
document_analysis_client = DocumentAnalysisClient(endpoint=endpoint, credential=AzureKeyCredential(key))

@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_receipt():
    """Upload receipt image, save it to GCS, and process it."""
    if request.method == 'POST':
        if 'receipt_image' not in request.files:
            return render_template('upload_receipt.html', error="No file selected.")
        file = request.files['receipt_image']
        if file.filename == '':
            return render_template('upload_receipt.html', error="No file selected.")
        try:
            destination_blob_name = f"uploads/{file.filename}"
            public_url = upload_to_bucket(file, destination_blob_name)

            file.seek(0)

            poller = document_analysis_client.begin_analyze_document("prebuilt-receipt", document=file)
            receipts = poller.result()

            receipt_details = []
            for receipt in receipts.documents:
                receipt_data = {}
                merchant_name = receipt.fields.get("MerchantName")
                merchant_name = merchant_name.value if merchant_name else "N/A"
                receipt_data["Merchant Name"] = merchant_name

                transaction_date = receipt.fields.get("TransactionDate")
                if transaction_date and transaction_date.value:
                    transaction_date_value = transaction_date.value
                    if isinstance(transaction_date_value, date):
                        transaction_date = datetime.combine(transaction_date_value, datetime.min.time())
                    elif isinstance(transaction_date_value, datetime):
                        transaction_date = transaction_date_value
                    else:
                        transaction_date = "N/A"
                else:
                    transaction_date = "N/A"
                receipt_data["Transaction Date"] = transaction_date

                items = receipt.fields.get("Items").value if receipt.fields.get("Items") else []
                receipt_data["Number of Items"] = len(items)

                subtotal = receipt.fields.get("Subtotal")
                receipt_data["Total"] = subtotal.value if subtotal else "N/A"

                receipt_data["Receipt URL"] = public_url

                receipt_details.append(receipt_data)
                insert_into_bigquery(receipt_data)

            return render_template('results.html', receipts=receipt_details)

        except Exception as e:
            return render_template('upload_receipt.html', error=f"Error processing receipt: {e}")

    return render_template('upload_receipt.html')

@app.route('/view_receipts')
def view_receipts():
    """View all stored receipts from BigQuery."""
    client = bigquery.Client()
    query = f"""
        SELECT 
            id,
            `Merchant Name` AS merchant_name,
            `Transaction Date` AS transaction_date,
            `Number of Items` AS num_items,
            `Total` AS total,
            `Receipt URL` AS receipt_url
        FROM `{FULL_TABLE_ID}`
        ORDER BY transaction_date DESC
    """
    query_job = client.query(query)
    receipts = query_job.result()

    receipt_list = []
    for row in receipts:
        receipt_list.append({
            "id": row.id,
            "merchant_name": row.merchant_name,
            "transaction_date": row.transaction_date,
            "num_items": row.num_items,
            "total": row.total,
            "receipt_url": row.receipt_url
        })

    return render_template('view_receipts.html', receipts=receipt_list)


@app.route('/generate_report')
def generate_report():
    """Generate store-wise total purchase report."""
    client = bigquery.Client()
    query = f"""
        SELECT 
            `Merchant Name` AS store, 
            SUM(Total) AS total_purchase 
        FROM `{FULL_TABLE_ID}`
        WHERE Total IS NOT NULL  -- Exclude rows with NULL Total values
        GROUP BY store
        ORDER BY total_purchase DESC
    """
    query_job = client.query(query)
    results = query_job.result()


    labels = []
    values = []
    for row in results:
        if row.total_purchase is not None: 
            labels.append(row.store)
            values.append(row.total_purchase)

    if not labels or not values:
        return render_template('report.html', chart_path=None, error="No data available to generate the report.")

    from io import BytesIO
    import matplotlib.pyplot as plt

    buffer = BytesIO() 
    plt.figure(figsize=(8, 8))
    plt.pie(values, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.title("Store-Wise Total Purchases")
    plt.savefig(buffer, format='png')
    plt.close()
    buffer.seek(0)

    storage_client = storage.Client()
    bucket = storage_client.bucket("spend-analyzer-bucket")
    blob = bucket.blob("report_pie_chart.png")  
    blob.upload_from_file(buffer, content_type='image/png')
    blob.make_public()
    bucket_chart_url = blob.public_url

    return render_template('report.html', chart_path=bucket_chart_url, error=None)

if __name__ == '__main__':
    create_bigquery_dataset()
    create_bigquery_table()
    app.run(debug=True, port=5000)
