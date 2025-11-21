from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from src.api.routers.teams import router as teams_router
from src.api.routers.trends import router as trends_router  # si existant

app = FastAPI(title="NBA Analytics API", version="1.0.0")

# Mount static once at app level so templates can load CSS via /static/...
app.mount("/static", StaticFiles(directory="src/api/static"), name="static")

app.include_router(teams_router, prefix="/teams", tags=["Teams"])
app.include_router(trends_router, prefix="/trends", tags=["Trends"])
