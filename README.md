# piazza-fastapi-coursework
BBK Advanced Cloud Computing - Piazza REST API Coursework

Piazza is a cloud-native forum where registered users can publish posts on prescribed topics; other users can comment and react to them.

## Technologies

- Python
- FastAPI
- SQL ALchemy and SQLite for data persistence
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



2. Create a virtual Environment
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

5. Run the FastAPI applicatioon

```bash
uvicorn main:app --reload
```
6. Access the application


API URL: http://127.0.0.1:8000

Swagger UI URL: http://127.0.0.1:8000/docs