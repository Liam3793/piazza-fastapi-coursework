from fastapi import FastAPI

import models
from database import engine
from routers import auth,posts


def create_app(db_engine=engine):
    app = FastAPI()

    models.Base.metadata.create_all(bind=db_engine)

    @app.get("/")
    def home():
        return {
            "message": "Piazza API v2"
        }

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            }

    app.include_router(auth.router)
    app.include_router(posts.router)

    return app



