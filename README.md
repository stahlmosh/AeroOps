# AeroOps · Airport Operations Management

A Python and MySQL capstone starter for managing flights, gates, aircraft, airlines, and airport staff. It includes a responsive operations dashboard, flight schedule, flight creation and status updates, resource directories, a MySQL schema, and optional demo data.

## Run locally with MySQL

1. Install Python 3.10+ and MySQL Server. Create a MySQL database named `airport_ops` and a user with permission to create/read/update records. You can run `schema.sql` in MySQL Workbench to create the tables and sample rows, or let the Flask CLI create tables and seed demo data.
2. Open this folder in VS Code and create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Set the connection string. Copy `.env.example` to `.env`, replace the MySQL password, and set it in your terminal. Flask does not automatically read `.env`, so easiest is to set the variable directly:

   ```powershell
   $env:DATABASE_URL = "mysql+pymysql://root:YOUR_PASSWORD@localhost/airport_ops"
   ```

4. Create tables and starter data:

   ```powershell
   flask --app app init-db
   flask --app app seed-demo
   ```

   If you already ran `schema.sql`, skip `init-db` and do not run `seed-demo` (the SQL file already includes sample data).

5. Start the app and open the local address Flask prints:

   ```powershell
   flask --app app run --debug
   ```

## Database design

- `airlines` owns airline identity and carrier code.
- `aircraft` belongs to an airline and stores registration, model, and passenger capacity.
- `gates` stores terminal and current availability.
- `staff` stores employee number, role, shift, and terminal assignment.
- `flights` connects an airline and aircraft, optionally a gate, with route, scheduled time, direction, and status.

The foreign keys make the data model suitable for demonstrating relationships and joins. For example, the schedule joins flights to their airline, aircraft, and gate.

## Deploy on Vercel

Vercel supports Flask apps on its Python runtime and can serve this app as a web application. The app still needs a **separately hosted MySQL database**: the MySQL server on your laptop is not reachable by a deployed Vercel app. Vercel's built-in Marketplace database integrations currently focus on Postgres and other database types, so keep MySQL with a managed MySQL provider that permits secure connections from Vercel.

1. Push this project to a GitHub repository. Do not commit `.env` or database credentials.
2. Create a managed MySQL database with a provider that allows remote connections. Run `schema.sql` against it, or deploy first and run `flask --app app init-db` locally with its connection string.
3. Import the GitHub repository in Vercel. Vercel detects the Flask app and Python dependencies; no separate front-end build command is needed.
4. In the Vercel project settings, add these environment variables for the deployment environments you use:

   - `DATABASE_URL` — `mysql+pymysql://USER:PASSWORD@HOST:3306/airport_ops` (URL-encode special characters in the password)
   - `SECRET_KEY` — a long random secret

5. Redeploy after setting the variables. Open the deployment URL and confirm the dashboard can read the database.

For local development, keep using the MySQL server on your computer and set `DATABASE_URL` in the terminal as shown above. Never put database credentials in browser code or commit them to a public repository. A GitHub Pages site alone cannot run this Flask application; Vercel hosts both this Flask app and its templates.

## Scope

This starter supports adding flights and updating flight status. The flight boards provide search across flight, route, airline, aircraft, and gate; arrival/departure and status filters; browser-local pinned flights; and an animated flight details panel with route, schedule, aircraft, and gate information. The route motion is illustrative of the planned route, not live aircraft tracking. Motion respects reduced-motion preferences. Airlines, aircraft, gates, and staff are currently read-only directories backed by MySQL; they can be expanded with add/edit forms as a next project milestone.
