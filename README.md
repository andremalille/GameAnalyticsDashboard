# Game Analytics Dashboard API

A high-performance, asynchronous REST API built with **FastAPI** to collect, validate, and analyze real-time telemetry data from multiple games (mocks events from games such as *Farmer Valley*, *Shoot and Strike*, and *Gacha1999*). 

The system uses **PostgreSQL** with advanced JSONB querying and window functions for analytical aggregations, and uses **WebSockets** for broadcasting live events. Fully containerized with **Docker** and fully covered by integration tests.

---

## Features

* **Fast & Smooth Data Saving:** The API doesn't make users wait while it saves data to the database. It handles things in the background and instantly returns a success status (`202 Accepted`).
* **Smart Analytics for Different Games:** It tracks specific stats based on the game events - like which weapon has the most headshots, which crops make the most money, or how lucky players get with gacha banner pulls.
* **Safe & Secure Login:** Uses modern token-based security (JWT) so the endpoints data is safe from unauthorized users.
* **Fully Tested Code:** Includes a solid pack of automatic tests that launch a clean, temporary database to make sure all complex SQL math and logic work correctly.
* **Dockerized Infrastructure:** One-command setup for the application and database.

---

## Tech Stack

* **Framework:** FastAPI (Python 3.12+)
* **Database:** PostgreSQL 16
* **ORM:** SQLAlchemy 2.0 (Asynchronous with `asyncpg`)
* **Security:** Passlib (bcrypt), PyJWT
* **Testing:** Pytest, pytest-asyncio, HTTPX


## Getting Started

### 1. Clone and Configure

Clone the repository and copy the example environment variables file to `.env`:
```
git clone https://github.com/andremalille/GameAnalyticsDashboard.git
cd GameAnalyticsDashboard
cp .env.example .env
```

### 2. Run with Docker Compose 

To build the FastAPI application image and spin up the PostgreSQL container in a shared network, simply run:
```
docker-compose up --build
```
The API will now be live and accepting traffic at: **`http://localhost:8000`**

The Interactive Swagger UI documentation can be accessed at: **`http://localhost:8000/docs`**

Realtime logs from all games can be accessed at: **`http://localhost:8000/api/dashboard/live`**

## Testing

To run tests or seed the database with mock events, you use your local virtual environment while the PostgreSQL database runs inside Docker (since ports `5432` and `8000` are securely forwarded to your host machine).

### 1. Setup Local Environment

Create a virtual environment and install the required dependencies:
```
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the Tests

Execute `pytest` to run all integration tests. The test runner will automatically trigger the database seeding function (`mock_game_events`) to insert 27 different game events into the test database and verify the analytical calculations:
```
pytest -v
```

### 3. Run Simulated Telemetry Generator

If you want to flood the main database with gameplay events and watch them stream in real-time on your live dashboard, run the generator script:
```
python scripts/generator.py
```