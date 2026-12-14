from flask import Flask, render_template, request, redirect, url_for, session, flash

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


if __name__ == '__main__':
    app.run(debug=True)