from fastapi import FastAPI
from pydantic import BaseModel
from app.brain import process

app = FastAPI(title="Franz AI Brain Agent")


class BrainRequest(BaseModel):
    text: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/brain/process")
def brain_process(req: BrainRequest):
    return process(req.text)
