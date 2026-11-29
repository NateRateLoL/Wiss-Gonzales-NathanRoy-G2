# Wiss – Find Your Own Spot to Connect!

Wiss is a Django-based Wi-Fi router selection system designed to help students and teachers identify and select available campus Wi-Fi routers. It displays router locations, connection counts, and capacity so users can choose an available connection.

## Features

### Core Feature: Wi-Fi Router Selection
- View available campus routers.
- View router locations and connection counts.
- Select an available router.
- Prevent selection of full or unavailable routers.
- Switch between routers.
- Disconnect from a selected router.

### Standard Features
- User registration and login.
- Student and Teacher roles.
- Role-based dashboard access.
- User profile management.
- Secure password handling through Django authentication.

### Administration
- Django Admin access for authorized administrators.
- Create, view, update, and delete router records.

## Technologies Used

- Python
- Django
- PostgreSQL (Supabase)
- HTML and CSS
- Git and GitHub

## Installation and Setup

### 1. Clone the repository

```cmd
git clone https://github.com/NateRateLoL/Wiss-Gonzales-NathanRoy-G2.git
cd Wiss-Gonzales-NathanRoy-G2
```

### 2. Create and activate a virtual environment

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

Add your own configuration values:

```env
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=your-database-host
DB_PORT=5432
```

**Important:** Never commit your `.env` file or share database credentials publicly.

### 5. Apply database migrations

```cmd
python manage.py migrate
```

### 6. Create an administrator account

```cmd
python manage.py createsuperuser
```

### 7. Run the development server

```cmd
python manage.py runserver --insecure
```

Open `http://127.0.0.1:8000/` in your browser.

Note: `--insecure` is used here for local development because DEBUG is disabled. It is not a production static-file serving solution.

## Running Automated Tests

Run the complete test suite using:

```cmd
python manage.py test --keepdb
```

The current test suite contains **17 automated tests** covering:

- Router dashboard display.
- Router selection and disconnection.
- Full and unavailable router restrictions.
- Invalid router selection.
- Duplicate selection prevention.
- Router switching and connection counts.
- Authentication and registration.
- Role-based dashboard access.
- Profile login requirements.

## Project Applications

- `accounts` – User registration, authentication, profiles, and role management.
- `routers` – Router dashboard and Wi-Fi router selection functionality.

## Repository

GitHub: https://github.com/NateRateLoL/Wiss-Gonzales-NathanRoy-G2

## Development Branching Strategy

- `main` – Stable release branch.
- `develop` – Integration branch.
- `feature/*` – Feature development.
- `fix/*` – Bug fixes.
- `hardening/*` – Security and validation improvements.
- `test/*` – Automated testing.

Changes are submitted through Pull Requests before being merged into the integration or release branch.