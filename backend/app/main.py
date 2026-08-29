from fastapi import FastAPI

from app.api.routes import router as route_router


app = FastAPI(
    title="CoolRoute API",
    description=(
        "Thermal-aware intelligent route "
        "planning powered by FortyGuard."
    ),
    version="0.1.0",
)


app.include_router(
    route_router
)


@app.get("/")
def root():

    return {
        "project": "CoolRoute",
        "status": "running",
    }


@app.get("/health")
def health():

    return {
        "status": "ok",
    }