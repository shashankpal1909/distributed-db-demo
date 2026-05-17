import logging

from fastapi import FastAPI
from app.api.orders import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s:%(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

app = FastAPI()


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(router)
