# Productivity Notes App - Flask API

This is a backend API I built for a productivity notes app. Users can sign up, log in, and manage their own notes. All the routes are protected with JWT authentication so users can only see and edit their own stuff.

## What I Used

- Flask
- SQLAlchemy (ORM)
- Flask-Migrate (for database migrations)
- JWT for authentication
- Bcrypt for hashing passwords
- Faker (for creating test data)
- SQLite for development

## How to Install

```bash
# Clone the repo
git clone <repo-url>
cd Full-Auth-Flask-Backend--Productivity-App

# Install dependencies
pipenv install

# Activate virtual environment
pipenv shell

# Set up environment variables
cp .env.example .env

# Initialize and run migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# (Optional) Seed the database with fake data
python seed.py
```

## How to Run

```bash
flask run
```

or

```bash
python app.py
```

The API runs at `http://127.0.0.1:5000`.

## How to Test

```bash
pytest
```

## API Routes

### Auth Routes (no auth needed)
- POST /signup - Create a new account
- POST /login - Log in and get a token

### Protected Routes (auth required)
- GET /me - Get current user info
- DELETE /logout - Log out
- GET /notes - Get all your notes (paginated)
- POST /notes - Create a new note
- PATCH /notes/<id> - Update a note
- DELETE /notes/<id> - Delete a note

## Notes on Security

- Passwords are hashed with bcrypt before storing
- JWT tokens are used for authentication
- Users can only access their own notes
- When you log out, your token gets added to a blocklist so it can't be used again

## Project Structure

```
.
├── app.py              # Main app file
├── config.py           # Configuration
├── models.py           # Database models (User, Note)
├── seed.py             # Script to add fake data
├── resources/
│   ├── auth.py         # Auth endpoints
│   └── notes.py        # Notes CRUD endpoints
└── tests/
    ├── test_auth.py
    └── test_notes.py
```

That's pretty much it. Let me know if you have questions!
