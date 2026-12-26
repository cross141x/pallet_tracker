# Pallet Tracker

## Project structure

- `app/__init__.py`: Flask application factory and blueprint registration.
- `app/config.py`: environment-based configuration.
- `app/extensions.py`: shared database and migration extensions.
- `app/routes/`: route package, including the replens blueprint.
- `.env.example`: example environment variables.
- `.gitignore`: exclusions for local and generated files.
- `requirements.txt`: Python dependencies.

## Feature Branch
- these are important because it allows programmers to test new features without effecting the functionality of the stable release in the main branch.

## Setup

1. Clone the repository and open the `pallet_tracker/` directory.
2. Create a Python virtual environment:
   ```bash
   python3 -m venv venv
   ```
3. Activate the virtual environment (`source venv/bin/activate` on macOS/Linux, or `venv\Scripts\activate` on Windows).
4. Install project dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Environment Variables

1. Copy the template file to create your local environment file:
   ```bash
   cp .env.example .env
   ```
2. Set the required variables in `.env`:
   - `JWT_SECRET`: required secret key used for signing/verifying tokens (the app fails to start if missing).
   - `DATABASE_URL`: SQLAlchemy database URI (`development` falls back to `sqlite:///dev.db` if omitted; `testing` and `production` require it explicitly).
3. Never commit `.env` or real secrets to version control (`.env` is listed in `.gitignore`).

## Migrations

Once models and a `migrations/` folder are present in the project, use Flask-Migrate instead of editing database tables by hand.

- Apply existing migrations:
  ```bash
  flask --app "app:create_app()" db upgrade
  ```

- Check the current applied revision:
  ```bash
  flask --app "app:create_app()" db current
  ```

- Generate and apply a future migration:
  ```bash
  flask --app "app:create_app()" db migrate -m "describe change"
  flask --app "app:create_app()" db upgrade
  ```
