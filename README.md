# piazza-fastapi-coursework
BBK Advanced Cloud Computing - Piazza REST API Coursework

Piazza is a cloud-native forum where registered users can publish posts on prescribed topics; other users can comment and react to them.

## Technologies

- Python
- FastAPI
- SQLAlchemy and SQLite for data persistence
- JWT authentication
- pytest for automated testing
- Docker and Docker Hub
- Google Cloud and Google Kubernetes Engine (GKE) for deployment

## Prerequisites

Python 3.14.2 

pip — for installing Python dependencies.

Git — for cloning the repository.

## Setup

1. Clone the Repository

```bash
git clone https://github.com/Liam3793/piazza-fastapi-coursework.git
cd piazza-fastapi-coursework
```



2. Create a virtual environment
**MacOS/Linux:**

```bash
python3 -m venv .venv
```

3. Activate the virtual environment

```bash
source .venv/bin/activate
```

4. Install the dependencies

```bash
python -m pip install -r requirements.txt
```

5. Set the required configuration

The app needs a secret key for signing login tokens. Use your own long random value (never commit a real one):

```bash
export JWT_SECRET="replace-with-a-long-random-secret"
```

Optional: `DATABASE_URL` sets where the SQLite database is stored. If it isn't set, the app uses `piazza.db` in the project folder.

6. Run the FastAPI application

```bash
uvicorn main:app --reload
```

7. Access the application

- API URL: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## Running the tests

```bash
python -m pytest -v
```
