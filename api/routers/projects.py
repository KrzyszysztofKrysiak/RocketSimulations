import os
import json
from pathlib import Path
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/projects", tags=["Project Management"])

PROFILES_DIR = Path("config/engine_profiles")

@router.get("/")
async def list_projects():
    """
    List all saved engine profiles.
    """
    if not PROFILES_DIR.exists():
        return {"projects": []}
        
    projects = []
    for file in PROFILES_DIR.glob("*.json"):
        projects.append(file.stem)
    return {"projects": projects}

@router.get("/{name}")
async def get_project(name: str):
    """
    Get a specific project profile.
    """
    file_path = PROFILES_DIR / f"{name}.json"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")
