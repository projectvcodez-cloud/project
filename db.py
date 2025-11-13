```python
import sqlite3
from passlib.hash import bcrypt
import datetime

# Database setup
def init_db():
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paragraphs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            content TEXT NOT NULL,
            ncert_chapter TEXT NOT NULL,
            ncert_link TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            text TEXT NOT NULL,
            option1 TEXT NOT NULL,
            option2 TEXT NOT NULL,
            option3 TEXT NOT NULL,
            option4 TEXT NOT NULL,
            correct_option TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            question_id TEXT NOT NULL,
            user_answer TEXT NOT NULL,
            correct BOOLEAN NOT NULL,
            subject TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doubts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            response TEXT NOT NULL
        )
    ''')

    # Insert Physics paragraph
    cursor.execute('''
        INSERT OR IGNORE INTO paragraphs (subject, content, ncert_chapter, ncert_link)
        VALUES (?, ?, ?, ?)
    ''', (
        'Physics',
        'Work, Energy, and Power: Work is said to be done when a force causes a displacement in the direction of the force. It is calculated as the product of force and displacement (W = F × d × cosθ). If there is no displacement or the force is perpendicular to displacement, no work is done. Energy is the capacity to do work. It exists in many forms, such as kinetic energy (energy of motion) and potential energy (energy due to position). The work-energy theorem states that the work done by the net force on an object is equal to the change in its kinetic energy. Power is the rate at which work is done or energy is transferred, measured in watts (W). One watt equals one joule per second. Another unit of power used in daily life is the horsepower (1 HP = 746 W). The law of conservation of energy states that energy can neither be created nor destroyed, only transformed from one form to another. Understanding these principles helps in solving real-world problems related to machines, electricity, and motion.',
        'Chapter 6: Work, Energy and Power',
        'https://ncert.nic.in/textbook.php'
    ))

    # Insert Physics questions
    questions = [
        ('p1', 'Physics', 'Work is done only when:', 'Force is applied', 'Displacement occurs in the direction of force', 'Object is at rest', 'Mass is constant', 'Displacement occurs in the direction of force'),
        ('p2', 'Physics', 'The SI unit of power is:', 'Joule', 'Watt', 'Newton', 'Kilowatt-hour', 'Watt'),
        ('p3', 'Physics', 'What is the relation between work and kinetic energy?', 'Work equals potential energy', 'Work equals change in kinetic energy', 'Work equals velocity', 'Work equals displacement', 'Work equals change in kinetic energy'),
        ('p4', 'Physics', 'If no displacement occurs, then:', 'Work is maximum', 'No work is done', 'Energy is lost', 'Power increases', 'No work is done'),
        ('p5', 'Physics', 'One horsepower is equal to how many watts?', '1000 W', '500 W', '746 W', '1.5 kW', '746 W')
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO questions (question_id, subject, text, option1, option2, option3, option4, correct_option)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', questions)

    # Insert doubt responses
    cursor.execute('''
        INSERT OR IGNORE INTO doubts (query, response)
        VALUES (?, ?)
    ''', ('work energy', 'Work is force times displacement; energy is the capacity to do work, and power is the rate of work done.'))

    conn.commit()
    conn.close()

# User registration
def register_user(username, password):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    try:
        hashed_password = bcrypt.hash(password)
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Username already exists
    finally:
        conn.close()

# User login
def login_user(username, password):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    cursor.execute('SELECT user_id, password FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    if user and bcrypt.verify(password, user[1]):
        return user[0]  # Return user_id
    return None

# Get paragraph
def get_paragraph(subject):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    cursor.execute('SELECT content, ncert_ch religieux
    result = cursor.fetchone()
    conn.close()
    return result if result else None

# Get questions
def get_questions(subject):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM questions WHERE subject = ?', (subject,))
    questions = cursor.fetchall()
    conn.close()
    return [{
        'id': q[0],
        'question_id': q[1],
        'subject': q[2],
        'text': q[3],
        'option1': q[4],
        'option2': q[5],
        'option3': q[6],
        'option4': q[7],
        'correct_option': q[8]
    } for q in questions]

# Save answers
def save_answers(user_id, answers):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    for answer in answers:
        cursor.execute('''
            INSERT INTO answers (user_id, question_id, user_answer, correct, subject, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            answer['question_id'],
            answer['user_answer'],
            answer['correct'],
            answer['subject'],
            datetime.datetime.now()
        ))
    conn.commit()
    conn.close()

# Get doubt response
def get_doubt_response(query):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    cursor.execute('SELECT response FROM doubts WHERE query = ?', (query.lower(),))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else "Sorry, I don't have an answer for that. Try rephrasing your doubt."

# Get user answers for results
def get_user_answers(user_id):
    conn = sqlite3.connect('edubot.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM answers WHERE user_id = ?', (user_id,))
    answers = cursor.fetchall()
    conn.close()
    return [{
        'id': a[0],
        'user_id': a[1],
        'question_id': a[2],
        'user_answer': a[3],
        'correct': a[4],
        'subject': a[5],
        'timestamp': a[6]
    } for a in answers]

# Initialize the database
if __name__ == '__main__':
    init_db()
    print("Database initialized with Physics data.")
```

### Explanation
1. **Database Setup**:
   - Uses SQLite (`edubot.db`) for a lightweight, serverless database.
   - Creates tables for `users`, `paragraphs`, `questions`, `answers`, and `doubts`.
   - Populates the database with the Physics paragraph, 5 MCQs, and one doubt response, matching the frontend’s mock data.

2. **Tables**:
   - **users**: Stores `user_id`, `username`, and hashed `password` (using `bcrypt` for security).
   - **paragraphs**: Stores `subject`, `content`, `ncert_chapter`, and `ncert_link`.
   - **questions**: Stores `question_id`, `subject`, `text`, `option1-4`, and `correct_option`.
   - **answers**: Stores `user_id`, `question_id`, `user_answer`, `correct`, `subject`, and `timestamp`.
   - **doubts**: Stores `query` and `response` for doubt handling.

3. **Functions**:
   - `init_db()`: Creates tables and inserts Physics data (paragraph, questions, doubt).
   - `register_user(username, password)`: Registers a user with a hashed password.
   - `login_user(username, password)`: Verifies credentials and returns `user_id`.
   - `get_paragraph(subject)`: Retrieves the paragraph for a subject.
   - `get_questions(subject)`: Retrieves all questions for a subject.
   - `save_answers(user_id, answers)`: Saves user answers with correctness and timestamp.
   - `get_doubt_response(query)`: Retrieves a response for a doubt query.
   - `get_user_answers(user_id)`: Retrieves all answers for a user for results.

4. **Security**:
   - Uses `passlib.bcrypt` to hash passwords, unlike the plain-text storage in `localStorage`.

5. **Data Alignment**:
   - Matches the frontend’s data structure (Physics paragraph, 5 MCQs, doubt response).
   - Questions have `question_id` (e.g., 'p1') to align with frontend IDs.

---

### Integration Notes
To use `db.py` with the frontend, you’d need a backend server (e.g., Flask) with API endpoints like:
- `POST /register`: Call `register_user`.
- `POST /login`: Call `login_user`.
- `GET /paragraph/:subject`: Call `get_paragraph`.
- `GET /questions/:subject`: Call `get_questions`.
- `POST /answers`: Call `save_answers`.
- `GET /doubt/:query`: Call `get_doubt_response`.
- `GET /user/:user_id/answers`: Call `get_user_answers`.

The frontend’s `script.js` would need to replace `localStorage` and mock data with `fetch` calls to these endpoints. For example:
```javascript
// Example fetch for questions
fetch(`/questions/Physics`)
  .then(response => response.json())
  .then(data => questions = data);
```

If you need the Flask server code or modified `script.js` to connect to the backend, let me know!

---

### Setup Instructions
1. **Install Dependencies**:
   ```bash
   pip install passlib[bcrypt]
   ```
2. **Run `db.py` to Initialize**:
   ```bash
   python db.py
   ```
   This creates `edubot.db` and populates it with Physics data.
3. **Use in Backend**:
   Import `db.py` functions into a Flask app to handle API requests.
4. **Test Database**:
   Use an SQLite viewer (e.g., DB Browser for SQLite) to verify the tables and data.

---

### Testing
- Run `python db.py` to initialize the database.
- Test functions manually in Python:
  ```python
  from db import *
  init_db()
  print(register_user("test", "test123"))  # True if successful
  print(login_user("test", "test123"))     # Returns user_id
  print(get_paragraph("Physics"))          # Returns paragraph tuple
  print(get_questions("Physics"))          # Returns list of 5 questions
  print(get_doubt_response("work energy")) # Returns response
  ```
- Verify `edubot.db` contains the correct data using an SQLite client.

---

### Notes
- **Physics Only**: Only Physics data is included, as per your requirement.
- **Frontend Integration**: The frontend still uses `localStorage`. To switch to this database, you’d need to update `script.js` to make API calls and set up a Flask server.
- **Security**: Passwords are hashed with `bcrypt` for better security than the frontend’s plain-text `localStorage`.
- **Scalability**: SQLite is suitable for a demo. For production, consider PostgreSQL or MySQL.
- **Styling**: No changes to `styles.css` or frontend files, as this is a backend addition.

If the questions are still not showing in the frontend or you need help with the Flask API, frontend integration, or specific styling tweaks, please provide more details, and I’ll assist further!