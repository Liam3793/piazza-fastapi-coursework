from fastapi import FastAPI 

app = FastAPI()

@app.get("/")
def demo():
    return {
        "name": "Piazza Start Message",
        "description": "Initial Set-Up is working"
    }


@app.get("/")
def home():
    return {
        "name": "University API",
        "version": "1.0.0",
        "description": " A simple API to fetch university student data.",
        "endpoints": {
            "root": "GET /",
            "all_students": "GET /students",
            "student_by_id": "GET /students/s1"
        }
    }