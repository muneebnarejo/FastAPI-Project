from fastapi import FastAPI

app = FastAPI(
    title="Task API",
    version="1.0",
)


@app.get("/", summary="Hello, server")
def root():
    return {"message": "Hello, FastAPI!"}
