# test_mysql.py
import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="yash"
    )
    print("✅ Connected to MySQL successfully!")
except mysql.connector.Error as err:
    print("❌ Error:", err)
