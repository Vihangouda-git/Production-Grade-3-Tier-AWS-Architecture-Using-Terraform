from flask import Flask, request, jsonify
import mysql.connector
import boto3
import json
import os

app = Flask(__name__)

# AWS Secrets Manager configuration
SECRET_ARN = os.environ.get("DB_SECRET_ARN")
REGION = os.environ.get("AWS_REGION", "ap-south-1")

def get_db_credentials():
    client = boto3.client("secretsmanager", region_name=REGION)

    response = client.get_secret_value(SecretId=SECRET_ARN)

    return json.loads(response["SecretString"])

def get_connection():
    credentials = get_db_credentials()

    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        user=credentials["username"],
        password=credentials["password"],
        database=os.environ.get("DB_NAME", "appdb"),
        port=3306
    )

@app.route("/")
def home():
    return """
    <h1>Production Grade Three Tier AWS Architecture</h1>
    <h2>Flask Application Running Successfully!</h2>
    <p>Connected application tier powered by AWS EC2.</p>
    <p>Database: Amazon RDS MySQL</p>
    """

@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/db-test")
def db_test():
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "database_status": "connected",
            "mysql_version": version[0]
        })

    except Exception as error:
        app.logger.exception("Database connection failed")
        return jsonify({
            "database_status": "error",
            "message": "Database connection failed"
        }), 500

@app.route("/records", methods=["POST"])
def create_record():
    data = request.get_json(silent=True) or {}
    name = data.get("name")

    if not name or not isinstance(name, str):
        return jsonify({"error": "A valid name is required"}), 400

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute(
            "INSERT INTO records (name) VALUES (%s)",
            (name,)
        )

        connection.commit()
        record_id = cursor.lastrowid

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Record created successfully",
            "id": record_id,
            "name": name
        }), 201

    except Exception:
        app.logger.exception("Record creation failed")
        return jsonify({"error": "Unable to create record"}), 500

@app.route("/records", methods=["GET"])
def get_records():
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM records ORDER BY id DESC")
        records = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(records)

    except Exception:
        app.logger.exception("Record retrieval failed")
        return jsonify({"error": "Unable to retrieve records"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)