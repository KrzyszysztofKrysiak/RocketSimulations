from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
from pathlib import Path

# Dodaj główny folder do PYTHONPATH
_PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from api.routers import engine, flight, projects

app = FastAPI(
    title="ZORZA System API",
    description="Backend API for the ZORZA rocket simulation system",
    version="3.0.0"
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # w środowisku produkcyjnym trzeba to zawęzić
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Wpięcie routerów
app.include_router(engine.router)
app.include_router(flight.router)
app.include_router(projects.router)

@app.get("/")
async def root():
    return {"message": "Welcome to ZORZA API. Visit /docs for Swagger documentation."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
