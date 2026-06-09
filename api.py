from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from core.entities import Entity, Domain, Email
from core.transforms import AVAILABLE_TRANSFORMS

app = FastAPI(title="Antigravity OSINT API")

# Simulated in-memory database of found entities
GLOBAL_GRAPH: List[Entity] = []

class InvestigateRequest(BaseModel):
    type: str
    value: str

class TransformRequest(BaseModel):
    transform_name: str
    target_type: str
    target_value: str

import json
import os

@app.get("/api/tools")
def get_tools():
    tools_path = "data/tools.json"
    if os.path.exists(tools_path):
        with open(tools_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"tools": []}

@app.post("/api/investigate", response_model=Entity)
def investigate(req: InvestigateRequest):
    entity = None
    if req.type.lower() == "domain":
        entity = Domain(value=req.value)
    elif req.type.lower() == "email":
        entity = Email(value=req.value)
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported entity type: {req.type}")

    GLOBAL_GRAPH.append(entity)
    return entity

@app.post("/api/transform", response_model=List[Entity])
def run_transform(req: TransformRequest):
    t_name = req.transform_name.lower()
    if t_name not in AVAILABLE_TRANSFORMS:
        raise HTTPException(status_code=404, detail=f"Transform {req.transform_name} not found")

    transform = AVAILABLE_TRANSFORMS[t_name]
    
    if req.target_type.lower() == "domain":
        target_entity = Domain(value=req.target_value)
    elif req.target_type.lower() == "email":
        target_entity = Email(value=req.target_value)
    else:
        target_entity = Entity(type=req.target_type, value=req.target_value)

    results = transform.run(target_entity)
    
    for r in results:
        GLOBAL_GRAPH.append(r)
        
    return results

@app.get("/api/graph", response_model=List[Entity])
def get_graph():
    return GLOBAL_GRAPH
