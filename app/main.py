import uvicorn
from fastapi import FastAPI
from app.controller.task_controller import router as task_router


app = FastAPI(
title="Manager_testing_task",
    description="API тествого сервиса Manager",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

app.include_router(task_router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
