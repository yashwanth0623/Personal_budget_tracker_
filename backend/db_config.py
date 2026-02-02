import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="budgetuser",
    password="budget123",
    database="budget_tracker"
)
