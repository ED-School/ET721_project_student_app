# ET721_project_student_app
A Student Learning App with several features

## Repository Structure

```text
ET721_project_student_app/
├── app.py
├── README.md
├── static/
│   ├── script.js
│   └── style.css
└── templates/
    ├── base.html
    ├── blog_base.html
    ├── blog_index.html
    ├── blogs.html
    ├── dashboard.html
    ├── image_upload.html
    ├── login.html
    ├── signup.html
    └── todo.html
```

## Routes

| Route | Methods | Description |
| --- | --- | --- |
| `/` | GET | Redirects to the login page. |
| `/login` | GET, POST | Displays the login form and authenticates a user. |
| `/signup` | GET, POST | Displays the signup form and creates a new user account. |
| `/dashboard` | GET | Displays the dashboard for a logged-in user. |
| `/logout` | GET | Clears the user session and redirects to login. |
| `/todo` | GET | Displays the to-do list page. |
| `/get_tasks` | GET | Returns all to-do tasks as JSON. |
| `/add_task` | POST | Adds a task using JSON data. |
| `/complete_task` | POST | Updates a task's completed state using JSON data. |
| `/delete_task` | POST | Deletes a task using JSON data. |
| `/blogs` | GET | Lists blog posts and their comments and likes. |
| `/add_blog` | GET, POST | Displays the blog form and creates a new blog post. |
| `/blogs/<blog_id>/comments` | POST | Adds a comment to a blog; requires login. |
| `/blogs/<blog_id>/like` | POST | Likes or unlikes a blog; requires login. |
| `/image_upload` | GET | Displays uploaded images. Requires login. |
| `/upload` | POST | Uploads an image and saves it to the database. |
| `/download/<image_id>` | GET | Downloads an uploaded image. |
| `/delete/<id>` | DELETE | Deletes an uploaded image and its file. |

## Application Components

- **Flask application:** `app.py` creates the Flask app and runs the development
  server with debugging enabled when executed directly.
- **Database connection:** MySQL Connector is configured to connect to the
  `user_login` database on `127.0.0.1` using the `flaskuser` account.
- **Database initialization:** `initialize_app_schema()` creates the
  `blog_comments` and `blog_likes` tables and adds the `completed` column to
  `tasks` when needed. It runs before each request until initialization is
  complete.
- **Authentication:** Flask sessions track the logged-in username and user ID.
  The login-required decorator protects comment and like actions.
- **Templates:** Flask renders Jinja templates from the `templates/` directory
  for login, signup, dashboards, blogs, tasks, and image uploads.
- **Task management:** JSON endpoints retrieve, add, complete, and delete tasks
  stored in the MySQL `tasks` table.
- **Blog features:** Blog pages support creating posts, comments, likes, and
  unlikes through the MySQL `blog`, `blog_comments`, and `blog_likes` tables.
- **Image uploads:** Images are validated against PNG, JPG, JPEG, and GIF
  extensions, stored in `static/uploads`, and tracked in the `images` table.
- **Flash messages:** Flask flash messages inform users about login failures,
  account creation, and invalid comments.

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