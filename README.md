# Piazza Discussion Platform

Piazza is a cloud-native forum where registered users publish topic-based posts, and other users can comment on and react to them. Users can also browse posts by topic and expiry status.

## Technologies

- Python
- FastAPI
- SQLAlchemy and SQLite for data persistence
- JWT authentication
- pytest for automated testing
- Docker and Docker Hub
- Google Cloud and Google Kubernetes Engine (GKE) for deployment

## Prerequisites

- Python 3.10+
- pip, for installing Python dependencies
- Git, for cloning the repository
- Docker, for running the container (optional: a Docker Hub account)
- A Google Cloud account, for the Kubernetes (GKE) deployment

## Running locally

### 1. Clone the repository

```
git clone https://github.com/Liam3793/piazza-fastapi-coursework.git
cd piazza-fastapi-coursework
```

### 2. Create a virtual environment

macOS/Linux:

```
python3 -m venv .venv
```

Windows PowerShell:

```
python -m venv .venv
```

### 3. Activate the virtual environment

macOS/Linux:

```
source .venv/bin/activate
```

Windows PowerShell:

```
.venv\Scripts\Activate.ps1
```

### 4. Install the requirements

```
python -m pip install -r requirements.txt
```

### 5. Set the JWT secret

Generate a long random value (never commit a real one):

```
python -c "import secrets; print(secrets.token_hex(32))"
```

Then set it, replacing the placeholder with your generated value.

macOS/Linux:

```
export JWT_SECRET="replace-with-a-long-random-secret"
```

Windows PowerShell:

```
$env:JWT_SECRET="replace-with-a-long-random-secret"
```

Optional: `DATABASE_URL` sets where the SQLite database is stored. If it isn't set, the app uses `piazza.db` in the project folder.

### 6. Run the application

```
uvicorn main:app --reload
```

### 7. Open the application

- API URL: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## Running the tests

### 1. Activate the virtual environment

Complete steps 1–4 of Running locally first, then make sure the virtual environment is active.

### 2. Run the tests

```
python -m pytest -v
```

The tests use their own temporary database and test secret, so they don't need `JWT_SECRET` set or touch `piazza.db`.

## Running with Docker

Run these commands from the project folder.

### 1. Create the configuration file

macOS/Linux:

```
cp -i .env.example .env
chmod 600 .env
```

Windows PowerShell:

```
Copy-Item .env.example .env
```

### 2. Set the JWT secret

Generate a value and paste it into `.env` as the `JWT_SECRET` value:

```
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Build the Docker image

```
docker build -t piazza-api:1 .
```

The published image is also available: `docker pull lcost08/piazza-api:v1`

### 4. Run the container

macOS/Linux:

```
docker volume create piazza-data
docker run -d --name piazza-api -p 80:8000 --env-file .env \
  --mount type=volume,source=piazza-data,target=/data \
  piazza-api:1
```

Windows PowerShell:

```
docker volume create piazza-data
docker run -d --name piazza-api -p 80:8000 --env-file .env --mount type=volume,source=piazza-data,target=/data piazza-api:1
```

The container starts the app with uvicorn automatically.

### 5. Check the application

Open these in a browser:

- Health check: http://127.0.0.1/health
- Swagger UI: http://127.0.0.1/docs

On a VM, replace `127.0.0.1` with the VM's external IP.

Expected response from the health check:

```
{"status":"ok"}
```

### 6. Clean up

```
docker stop piazza-api
docker rm piazza-api
```

The `piazza-data` volume keeps the database.

## Running on Kubernetes (GKE)

### Before you start

- A Google Cloud project with the Kubernetes Engine API enabled
- Google Cloud Shell (it includes `gcloud` and `kubectl`)

### 1. Create the cluster

```
gcloud container clusters create piazza-gke --zone europe-west1-b --num-nodes 1 --machine-type e2-standard-2 --disk-size 30
```

### 2. Get the code

```
git clone https://github.com/Liam3793/piazza-fastapi-coursework.git
cd piazza-fastapi-coursework
```

### 3. Create the JWT secret

```
JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_hex(32))")
kubectl create secret generic piazza-secret --from-literal=JWT_SECRET="$JWT_SECRET"
unset JWT_SECRET
```

### 4. Deploy

```
kubectl apply -f k8s/
kubectl get service piazza-api --watch
```

When an `EXTERNAL-IP` appears, press Ctrl + C and open `http://<EXTERNAL-IP>/docs`.

### 5. Update to a new version

Change the image tag in `k8s/deployment.yaml`, then:

```
kubectl apply -f k8s/deployment.yaml
```

### 6. Clean up

```
kubectl delete -f k8s/
kubectl delete secret piazza-secret
gcloud container clusters delete piazza-gke --zone europe-west1-b --quiet
```

Deleting the PersistentVolumeClaim also deletes its disk.