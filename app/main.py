from fastapi import FastAPI

app = FastAPI(
    title="FastAPI Project",
)


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "Hello World",
    }