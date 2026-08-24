from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="CoolRoute API",
    description=(
        "Thermal-aware pedestrian route recommendation "
        "API powered by FortyGuard environmental data."
    ),
    version="0.1.0",
)


app.include_router(router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "CoolRoute API",
    }