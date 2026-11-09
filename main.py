from fastapi import FastAPI 

app = FastAPI()

@app.get("/")
def demo():
    return {
        "name": "Piazza Start Message",
        "description": "Initial Set-Up is working"
    }

