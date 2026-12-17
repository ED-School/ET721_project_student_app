from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

import mysql, mysql.connector

from werkzeug.security import generate_password_hash, check_password_hash

from functools import wraps

app = Flask(__name__)

app.secret_key = "dev_secret_key"

db_config = {
    'host' : '127.0.0.1',
    'user' : 'flaskuser',
    'password' : 'password123',
    'database' : 'user_login'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods = ["GET", "POST"])
def login():
    if request.method == 'POST':
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user =cursor.fetchone()

        if user:
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password")
            conn.close()

    return render_template("login.html")

@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username = session['username'])
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/signup', methods = ["GET", "POST"])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (username, email, password))
            conn.commit()
            flash("Account created successfully! Please log in.")
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            flash(f"Database error: {err}")
            return redirect(url_for('signup'))
        
        finally:
            conn.commit()
            conn.close()
    
    return render_template('signup.html')

@app.route('/todo')
def to_do():
    return render_template("todo.html")

@app.route("/get_tasks", methods = ["GET"])
def get_task():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary = True)
        cursor.execute("SELECT id, task FROM tasks ORDER BY id")
        tasks = cursor.fetchall()
        return jsonify(tasks)
    except mysql.connector.Error:
        app.logger.exception("Failed to load tasks")
        return jsonify({"error": "Unable to load tasks"}), 500
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


@app.route("/add_task", methods = ["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"error": "A task is required"}), 400

    task = data.get("task")
    if not isinstance(task, str) or not task.strip():
        return jsonify({"error": "A non-empty task is required"}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (task) VALUES (%s)", (task.strip(),))
        conn.commit()
        return jsonify({"status": "success"}), 201
    except mysql.connector.Error:
        app.logger.exception("Failed to add task")
        return jsonify({"error": "Unable to add task"}), 500
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


@app.route("/delete_task", methods = ["POST"])
def delete_task():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"error": "A valid task id is required"}), 400

    task_id = data.get("id")
    if isinstance(task_id, bool) or not isinstance(task_id, int) or task_id < 1:
        return jsonify({"error": "A valid task id is required"}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
        return jsonify({"status": "success"})
    except mysql.connector.Error:
        app.logger.exception("Failed to delete task")
        return jsonify({"error": "Unable to delete task"}), 500
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


if __name__ == '__main__':
    app.run(debug=True)