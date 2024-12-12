from flask import Flask, render_template, request, redirect, url_for
from models import create_bigquery_dataset, create_bigquery_table, upload_to_bucket

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_receipt():
    if request.method == 'POST':
        file = request.files.get('receipt_image')
        if not file:
            return "No file uploaded."
        public_url = upload_to_bucket(file, f"uploads/{file.filename}")
        return f"File uploaded successfully. View it here: {public_url}"
    return render_template('upload_receipt.html')


if __name__ == '__main__':
    create_bigquery_dataset()
    create_bigquery_table()
    app.run(debug=True, port=5000)
