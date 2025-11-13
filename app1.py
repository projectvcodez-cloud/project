from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import bcrypt
import jwt
import os
from dotenv import load_dotenv

app = Flask(__name__)
CORS(app)
load_dotenv()

# MySQL Configuration
db_config = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', 'your_mysql_password'),
    'database': os.getenv('MYSQL_DATABASE', 'edubot')
}

JWT_SECRET = os.getenv('JWT_SECRET', 'your_jwt_secret')
PORT = int(os.getenv('PORT', 5000))

# Database Connection
def get_db_connection():
    return mysql.connector.connect(**db_config)

# Authentication Middleware
def authenticate():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None, jsonify({'error': 'No token provided'}, 401)
    token = auth_header.split(' ')[1]
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return decoded['user_id'], None
    except jwt.InvalidTokenError:
        return None, jsonify({'error': 'Invalid token'}, 401)

# Register Endpoint
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}, 400)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'error': 'Username already exists'}, 400)
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, hashed_password)
        )
        conn.commit()
        return jsonify({'message': 'Registration successful'}), 201
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        cursor.close()
        conn.close()

# Login Endpoint
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, password FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password']):
            return jsonify({'error': 'Invalid credentials'}, 401)
        
        token = jwt.encode({'user_id': user['id']}, JWT_SECRET, algorithm='HS256')
        return jsonify({'user_id': user['id'], 'token': token})
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        cursor.close()
        conn.close()

# Paragraph Endpoint
@app.route('/paragraphs', methods=['GET'])
def get_paragraph():
    user_id, error = authenticate()
    if error:
        return error
    
    subject = request.args.get('subject')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT content, ncert_chapter, ncert_link FROM paragraphs WHERE subject = %s", (subject,))
        paragraph = cursor.fetchone()
        if not paragraph:
            return jsonify({'error': 'Paragraph not found'}, 404)
        return jsonify(paragraph)
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        cursor.close()
        conn.close()

# Questions Endpoint
@app.route('/questions', methods=['GET'])
def get_questions():
    user_id, error = authenticate()
    if error:
        return error
    
    subject = request.args.get('subject')
    score = request.args.get('score', 0, type=int)
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, text, option1, option2, option3, option4 FROM questions WHERE subject = %s ORDER BY RAND() LIMIT 5",
            (subject,)
        )
        questions = cursor.fetchall()
        return jsonify(questions)
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        cursor.close()
        conn.close()

# Submit Answer Endpoint
@app.route('/submit-answer', methods=['POST'])
def submit_answer():
    user_id, error = authenticate()
    if error:
        return error
    
    data = request.get_json()
    question_id = data.get('question_id')
    user_answer = data.get('user_answer')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT correct_option FROM questions WHERE id = %s", (question_id,))
        question = cursor.fetchone()
        if not question:
            return jsonify({'error': 'Question not found'}, 404)
        
        correct = user_answer == question['correct_option']
        cursor.execute(
            "INSERT INTO answers (user_id, question_id, user_answer, correct) VALUES (%s, %s, %s, %s)",
            (user_id, question_id, user_answer, correct)
        )
        conn.commit()
        return jsonify({'correct': correct})
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        cursor.close()
        conn.close()

# Results Endpoint
@app.route('/results', methods=['GET'])
def get_results():
    user_id, error = authenticate()
    if error:
        return error
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT COUNT(*) as progress FROM answers WHERE user_id = %s", (user_id,))
        progress = cursor.fetchone()['progress']
        
        cursor.execute(
            "SELECT SUM(CASE WHEN correct = 1 THEN 4 ELSE -1 END) as score FROM answers WHERE user_id = %s",
            (user_id,)
        )
        score = cursor.fetchone()['score'] or 0
        
        cursor.execute(
            """
            SELECT q.subject, SUM(CASE WHEN a.correct = 1 THEN 1 ELSE 0 END) as correct
            FROM answers a
            JOIN questions q ON a.question_id = q.id
            WHERE a.user_id = %s
            GROUP BY q.subject
            """,
            (user_id,)
        )
        subject_scores = cursor.fetchall()
        return jsonify({
            'progress': progress,
            'score': score,
            'subject_scores': subject_scores
        })
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        cursor.close()
        conn.close()

# Doubt Endpoint (Placeholder)
@app.route('/doubt', methods=['POST'])
def submit_doubt():
    user_id, error = authenticate()
    if error:
        return error
    
    data = request.get_json()
    query = data.get('query')
    # Placeholder: Integrate with xAI API
    response = f"Response to: {query}"
    return jsonify({'answer': response})

if __name__ == '__main__':
    app.run(port=PORT, debug=True)