# Campus Event Management System

Lightweight Streamlit app to manage a university festival: events, registrations, participants, food stalls and purchases.

## Quick Start

1. Clone the repo.
2. Create a virtual environment and install dependencies:
   ```sh
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -r [req.txt](req.txt)
   ```
3. Run the app:
   ```sh
   streamlit run [test_app.py](test_app.py)
   ```

## Files
- Main app: [test_app.py](test_app.py) — contains the Streamlit UI and DB logic (see [`get_connection`](test_app.py) for DB connection).
- Requirements: [req.txt](req.txt)
- Git ignore: [.gitignore](.gitignore)
- Bytecode cache folder: [__pycache__/](__pycache__/)

## Configuration
- The app connects to a MySQL database. Update credentials in [`get_connection`](test_app.py) before running.
- Recommended: move DB credentials to a separate config file (e.g., `config.py`) and add it to [.gitignore](.gitignore) to avoid committing secrets.

## Database
- The app expects a MySQL schema with tables for Event, Participant, Registration, Stall, Item, Stall_Item, Purchase and related stored procedures/functions used by the app.
- If you get DB errors, inspect [`get_connection`](test_app.py) and ensure your database, user, and stored procedures match the queries/calls in [test_app.py](test_app.py).

## Notes & Tips
- Streams and caching: the DB connection is provided by [`get_connection`](test_app.py) decorated with `@st.cache_resource` for reuse.
- If you modify DB credentials, restart Streamlit to pick up changes.
- For production, do not hardcode secrets in [test_app.py](test_app.py); use environment variables or a config file.

## Troubleshooting
- "Failed to connect to database": verify host/port/user/password in [`get_connection`](test_app.py).
- Missing Python packages: run `pip install -r [req.txt](req.txt)`.
- Streamlit UI not updating: restart Streamlit server.

## License
Add your preferred license here.
