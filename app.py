import os
import socket
import psycopg2
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Database configuration
DB_HOST = os.getenv("DB_HOST", "postgres-db")
DB_NAME = os.getenv("DB_NAME", "classdb")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.environ["DB_PASS"]


# Connect to PostgreSQL
def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        connect_timeout=3
    )


# Create table if it does not exist
def ensure_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                student_name VARCHAR(100) NOT NULL,
                note TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
    conn.commit()


# Flask home page
@app.route("/", methods=["GET", "POST"])
def index():

    container_id = socket.gethostname()
    container_ip = socket.gethostbyname(container_id)

    entries = []
    db_status = "Connected"
    error_msg = None

    try:
        conn = get_db_connection()

        try:
            ensure_table(conn)

            # Save form data into PostgreSQL
            if request.method == "POST":

                name = request.form.get("student_name", "").strip()
                note = request.form.get("note", "").strip()

                if name and note:
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO messages (student_name, note) VALUES (%s, %s);",
                            (name, note)
                        )

                    conn.commit()
                    return redirect(url_for("index"))

            # Fetch records from PostgreSQL
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, student_name, note, created_at "
                    "FROM messages ORDER BY id DESC;"
                )
                entries = cur.fetchall()

        finally:
            conn.close()

    except Exception:
        db_status = "Disconnected"
        error_msg = "Unable to connect to the database."

    return render_template(
        "index.html",
        entries=entries,
        container_id=container_id,
        container_ip=container_ip,
        db_host=DB_HOST,
        db_status=db_status,
        error_msg=error_msg
    )


# Start Flask application
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
