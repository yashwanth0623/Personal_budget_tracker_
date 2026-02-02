from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import mysql.connector



app = Flask(__name__)
CORS(app)
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="budgetuser",  # Use your MySQL username
        password="budget123",  # Use your MySQL password
        database="budget_tracker"  # Your database name
    )
    return connection
# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="budgetuser",
    password="budget123",  # Replace with your MySQL password
    database="budget_tracker"
)
cursor = db.cursor()

# Example query: Creating a new table (just an example)
cursor.execute("""
CREATE TABLE IF NOT EXISTS example_table (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
)
""")

# Commit the changes to the database (important after INSERT, UPDATE, DELETE)
db.commit()
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')
# Register endpoint

@app.route('/summary/<int:user_id>')
def summary(user_id):
    month = request.args.get('month')  # Format: 'YYYY-MM'
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.name AS category, SUM(e.amount) AS total
        FROM entries e
        JOIN categories c ON e.category_id = c.id
        WHERE e.user_id = %s AND c.type = 'expense' AND DATE_FORMAT(e.date, '%%Y-%%m') = %s
        GROUP BY c.name
    """, (user_id, month))
    data = cursor.fetchall()
    return jsonify(data)

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data['username']
    email = data['email']
    password = data['password']

    cursor = db.cursor()

    # Check for duplicate username
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    if cursor.fetchone():
        return jsonify({'error': 'Username already exists'}), 400

    # Insert new user
    cursor.execute("INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
                   (username, password, email))
    db.commit()
    return jsonify({'message': 'Registered'}), 200

# Login endpoint
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data['username']
    password = data['password']

    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
    user = cursor.fetchone()

    if user:
        
        return jsonify({'message': 'Login successful'}), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401
@app.route('/add-category', methods=['POST'])
def add_category():
    data = request.get_json()
    cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO categories (user_id, name, type) VALUES (%s, %s, %s)",
                       (data['user_id'], data['name'], data['type']))
        db.commit()
        return jsonify({'message': 'Category added'})
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)})

@app.route('/add-entry', methods=['POST'])
def add_entry():
    data = request.get_json()
    cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO entries (user_id, category_id, amount, date, description) VALUES (%s, %s, %s, %s, %s)",
                       (data['user_id'], data['category_id'], data['amount'], data['date'], data['description']))
        db.commit()
        return jsonify({'message': 'Entry added'})
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)})

@app.route('/set-budget', methods=['POST'])
def set_budget():
    data = request.get_json()
    cursor = db.cursor()
    try:
        cursor.execute("""INSERT INTO budgets (user_id, category_id, month, target_amount)
                          VALUES (%s, %s, %s, %s)
                          ON DUPLICATE KEY UPDATE target_amount = VALUES(target_amount)""",
                       (data['user_id'], data['category_id'], data['month'], data['target_amount']))
        db.commit()
        return jsonify({'message': 'Budget set'})
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)})

@app.route('/update-settings', methods=['POST'])
def update_settings():
    data = request.get_json()
    cursor = db.cursor()
    try:
        cursor.execute("""INSERT INTO settings (user_id, currency, timezone)
                          VALUES (%s, %s, %s)
                          ON DUPLICATE KEY UPDATE currency=%s, timezone=%s""",
                       (data['user_id'], data['currency'], data['timezone'],
                        data['currency'], data['timezone']))
        db.commit()
        return jsonify({'message': 'Settings updated'})
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)})

@app.route('/categories/<int:user_id>', methods=['GET'])
def get_categories(user_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, name, type FROM categories WHERE user_id = %s", (user_id,))
    return jsonify(cursor.fetchall())
def monthly_summary():
    user_id = 1  # Replace with dynamic user ID after login
    cursor = mysql.connection.cursor()

    # Fetch categories and their corresponding income/expense data for this month
    cursor.execute("""
        SELECT categories.name, categories.type, SUM(entries.amount) as total
        FROM entries
        JOIN categories ON entries.category_id = categories.id
        WHERE entries.user_id = %s AND MONTH(entries.date) = MONTH(CURDATE()) AND YEAR(entries.date) = YEAR(CURDATE())
        GROUP BY categories.name, categories.type
    """, (user_id,))
    
    summary_data = cursor.fetchall()
    cursor.close()

    # Prepare the data for the frontend
    categorized_expenses = {'income': [], 'expense': []}
    
    for category, category_type, total in summary_data:
        categorized_expenses[category_type].append({
            'category': category,
            'total': total
        })

    return jsonify(categorized_expenses)


@app.route('/monthly-summary')
def monthly_summary():
    user_id = 1  # Hardcoded user_id for testing, replace with session or authenticated user ID
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Fetch categories
    cursor.execute('SELECT * FROM categories WHERE user_id = %s', (user_id,))
    categories = cursor.fetchall()

    # Fetch entries
    cursor.execute('SELECT * FROM entries WHERE user_id = %s', (user_id,))
    entries = cursor.fetchall()

    # Fetch budgets
    cursor.execute('SELECT * FROM budgets WHERE user_id = %s', (user_id,))
    budgets = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('monthly_summary.html', categories=categories, entries=entries, budgets=budgets)

if __name__ == '__main__':
    app.run(debug=True)
