from flask import Flask, abort, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory

import mysql, mysql.connector

from werkzeug.security import generate_password_hash, check_password_hash

from functools import wraps

import os

from werkzeug.utils import secure_filename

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

app_schema_ready = False

def initialize_app_schema():
    global app_schema_ready
    if app_schema_ready:
        return

    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS blog_comments (
                    id INT NOT NULL AUTO_INCREMENT,
                    blog_id INT NOT NULL,
                    user_id INT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (id),
                    FOREIGN KEY (blog_id) REFERENCES blog(id) ON DELETE CASCADE,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS blog_likes (
                    blog_id INT NOT NULL,
                    user_id INT NOT NULL,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (blog_id, user_id),
                    FOREIGN KEY (blog_id) REFERENCES blog(id) ON DELETE CASCADE,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            cursor.execute("SHOW COLUMNS FROM tasks LIKE 'completed'")
            if cursor.fetchone() is None:
                cursor.execute(
                    "ALTER TABLE tasks ADD COLUMN completed BOOLEAN NOT NULL DEFAULT FALSE")
            connection.commit()
        finally:
            cursor.close()
    finally:
        connection.close()

    app_schema_ready = True

@app.before_request
def ensure_app_schema():
    initialize_app_schema()

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to comment or like a blog.")
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view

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
            session['user_id'] = user['id']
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

# To-Do List Routes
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
        cursor.execute("SELECT id, task, completed FROM tasks ORDER BY id")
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

@app.route("/complete_task", methods=["POST"])
def complete_task():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A task id and completion state are required"}), 400

    task_id = data.get("id")
    completed = data.get("completed")
    if (isinstance(task_id, bool) or not isinstance(task_id, int) or task_id < 1
            or not isinstance(completed, bool)):
        return jsonify({"error": "A valid task id and completion state are required"}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
        if cursor.fetchone() is None:
            return jsonify({"error": "Task not found"}), 404

        cursor.execute(
            "UPDATE tasks SET completed = %s WHERE id = %s",
            (completed, task_id))
        conn.commit()
        return jsonify({"status": "success", "completed": completed})
    except mysql.connector.Error:
        app.logger.exception("Failed to update task completion")
        return jsonify({"error": "Unable to update task"}), 500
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

# Blog Routes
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

@app.route("/blogs")
def blogs():
    connection = get_db_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT b.id, u.username, b.title, b.content, b.created_at,
                    (SELECT COUNT(*) FROM blog_comments c WHERE c.blog_id = b.id) AS comment_count,
                    (SELECT COUNT(*) FROM blog_likes l WHERE l.blog_id = b.id) AS like_count,
                    EXISTS (
                        SELECT 1 FROM blog_likes l
                        WHERE l.blog_id = b.id AND l.user_id = %s
                    ) AS liked_by_user
                FROM blog b
                JOIN users u ON b.user_id = u.id
                ORDER BY b.created_at DESC
            """, (session.get('user_id'),))
            blogs = cursor.fetchall()

            cursor.execute("""
                SELECT c.blog_id, u.username, c.content, c.created_at
                FROM blog_comments c
                JOIN users u ON c.user_id = u.id
                ORDER BY c.created_at
            """)
            comments = cursor.fetchall()
        finally:
            cursor.close()
    finally:
        connection.close()

    comments_by_blog = {blog['id']: [] for blog in blogs}
    for comment in comments:
        comments_by_blog[comment['blog_id']].append(comment)
    for blog in blogs:
        blog['comments'] = comments_by_blog[blog['id']]

    return render_template("blogs.html", blogs=blogs)

@app.route("/blogs/<int:blog_id>/comments", methods=["POST"])
@login_required
def add_blog_comment(blog_id):
    content = request.form.get("content", "").strip()
    if not content:
        flash("Comment cannot be empty.")
        return redirect(url_for("blogs", _anchor=f"blog-{blog_id}"))

    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT id FROM blog WHERE id = %s", (blog_id,))
            if cursor.fetchone() is None:
                abort(404)

            cursor.execute(
                "INSERT INTO blog_comments (blog_id, user_id, content) VALUES (%s, %s, %s)",
                (blog_id, session['user_id'], content))
            connection.commit()
        finally:
            cursor.close()
    finally:
        connection.close()

    return redirect(url_for("blogs", _anchor=f"blog-{blog_id}"))

@app.route("/blogs/<int:blog_id>/like", methods=["POST"])
@login_required
def set_blog_like(blog_id):
    action = request.form.get("action")
    if action not in {"like", "unlike"}:
        abort(400)

    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT id FROM blog WHERE id = %s", (blog_id,))
            if cursor.fetchone() is None:
                abort(404)

            if action == "like":
                cursor.execute("""
                    INSERT INTO blog_likes (blog_id, user_id) VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
                """, (blog_id, session['user_id']))
            else:
                cursor.execute(
                    "DELETE FROM blog_likes WHERE blog_id = %s AND user_id = %s",
                    (blog_id, session['user_id']))
            connection.commit()
        finally:
            cursor.close()
    finally:
        connection.close()

    return redirect(url_for("blogs", _anchor=f"blog-{blog_id}"))

@app.route("/add_blog", methods=["GET", "POST"])
def add_blog():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        connection = get_db_connection()
        try:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    "INSERT INTO blog (user_id, title, content) VALUES (%s, %s, %s)",
                    (session['user_id'], title, content))
                connection.commit()
            finally:
                cursor.close()
        finally:
            connection.close()

        return redirect(url_for("blogs"))

    return render_template("blog_index.html")

# Image upload routes
@app.route('/image_upload')
def image_upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, filename FROM images ORDER BY uploaded_at DESC")
            images = cursor.fetchall()
        finally:
            cursor.close()
    finally:
        connection.close()

    return render_template('image_upload.html', images=images)

# File upload configuration
app.config["UPLOAD_FOLDER"] = 'static/uploads'
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS

# upload route
@app.route('/upload', methods = ['POST'])
def upload():
    if 'image' not in request.files:
        return jsonify({'error': 'No file found'}), 400

    file = request.files['image']

    if file.filename == "":
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO images(filename) VALUES (%s)', (filename,))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'message': 'Image uploaded successfully'})

    return jsonify({'error': 'Invalid file type!'}), 400

@app.route('/download/<int:image_id>')
def download_image(image_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute('SELECT filename FROM images WHERE id = %s', (image_id,))
            image = cursor.fetchone()
        finally:
            cursor.close()
    finally:
        conn.close()

    if image is None:
        abort(404)

    return send_from_directory(
        app.config['UPLOAD_FOLDER'],
        image['filename'],
        as_attachment=True
    )

@app.route('/delete/<int:id>', methods=['DELETE'])
def delete_image(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT filename FROM images WHERE id = %s', (id,))
        image = cursor.fetchone()
        if image is None:
            return jsonify({'error': 'Image not found'}), 404

        cursor.execute('DELETE FROM images WHERE id = %s', (id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image['filename'])
    if os.path.exists(filepath):
        os.remove(filepath)

    return jsonify({'message': "Image deleted successfully"})

# Run the Flask application
if __name__ == '__main__':
    app.run(debug=True)