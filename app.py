
from flask import Flask, request
import psycopg2
import os

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "chaistall"),
        user=os.getenv("DB_USER", "chaiuser"),
        password=os.getenv("DB_PASSWORD", "chaipass")
    )

def initialize_database():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            price INTEGER
        )
    """)

    cur.execute("SELECT COUNT(*) FROM menu")
    count = cur.fetchone()[0]

    if count == 0:
        cur.execute("""
            INSERT INTO menu (name, price)
            VALUES
            ('Masala Chai', 15),
            ('Ginger Chai', 20),
            ('Elaichi Chai', 20),
            ('Samosa', 15)
        """)

    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def home():
    try:
        initialize_database()

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT name, price FROM menu")
        items = cur.fetchall()

        cur.close()
        conn.close()

        html = """
        <html>
        <head>
            <title>Chai Stall</title>
            <style>
                body {
                    font-family: Arial;
                    background: #fff3e0;
                    text-align: center;
                }
                h1 {
                    color: #8b4513;
                }
                .item {
                    background: white;
                    padding: 15px;
                    margin: 15px auto;
                    width: 300px;
                    border-radius: 10px;
                }
            </style>
        </head>
        <body>
            <h1>Chai Stall</h1>
            <h2>Our Menu</h2>
        """

        for name, price in items:
            html += f"""
            <div class="item">
                <h3>{name}</h3>
                <p>Price: ₹{price}</p>
            </div>
            """

        html += "</body></html>"

        return html

    except Exception as e:
        return f"Database connection error: {e}", 500

@app.route("/health")
def health():
    return "Chai Stall application is healthy"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
