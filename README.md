# ET721_project_student_app
A Student Learning App with several features

## Installation

### Prerequisites

- Python 3
- MySQL or MariaDB

### Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/ED-School/ET721_project_student_app.git
   cd ET721_project_student_app
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, activate the environment with:

   ```bash
   .venv\Scripts\activate
   ```

3. Install the required Python packages:

   ```bash
   pip install Flask mysql-connector-python
   ```

4. Start MySQL and create a database named `user_login`. The application
   expects a MySQL user named `flaskuser` with the password `password123`
   and access to this database:

   ```sql
   CREATE DATABASE user_login;
   CREATE USER 'flaskuser'@'127.0.0.1' IDENTIFIED BY 'password123';
   GRANT ALL PRIVILEGES ON user_login.* TO 'flaskuser'@'127.0.0.1';
   FLUSH PRIVILEGES;
   ```

   Create the `users`, `blog`, `tasks`, and `images` tables before starting
   the application. The application automatically creates the
   `blog_comments` and `blog_likes` tables and adds the `completed` column
   to `tasks` when it starts.

5. Run the Flask development server:

   ```bash
   python app.py
   ```

6. Open <http://127.0.0.1:5000> in your browser.