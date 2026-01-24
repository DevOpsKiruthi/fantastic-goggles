"""
FastAPI Server - REST API for the system
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Optional
import asyncio
import os
from orchestrator import Orchestrator
from database import Database

app = FastAPI(title="Azure AutoGen API", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = Orchestrator()
db = Database()


class GenerateRequest(BaseModel):
    """Request model for generation"""
    specifications: Dict
    project_name: Optional[str] = None


@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "running",
        "message": "Azure AutoGen API",
        "version": "1.0.0"
    }


@app.post("/generate")
async def generate(request: GenerateRequest):
    """Generate question, policy, and validator from specifications"""
    try:
        result = await orchestrator.generate_all(
            specifications=request.specifications,
            project_name=request.project_name
        )
        
        return {
            "success": True,
            "data": {
                "project_name": result["project_name"],
                "service_type": result["service_type"],
                "files": {
                    "question": result["question_path"],
                    "policy": result["policy_path"],
                    "validator": result["validator_path"]
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/questions")
async def list_questions():
    """List all generated questions"""
    try:
        questions = db.get_all_questions()
        return {
            "success": True,
            "data": questions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/question/{project_name}")
async def get_question(project_name: str):
    """Get specific question details"""
    try:
        question = db.get_generated_question(project_name)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        return {
            "success": True,
            "data": question
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{file_type}/{project_name}")
async def download_file(file_type: str, project_name: str):
    """Download generated files"""
    try:
        if file_type == "question":
            filepath = f"generated_outputs/questions/{project_name}_question.txt"
        elif file_type == "policy":
            filepath = f"generated_outputs/policies/{project_name}_policy.json"
        elif file_type == "validator":
            filepath = f"generated_outputs/validators/{project_name}_validator.js"
        else:
            raise HTTPException(status_code=400, detail="Invalid file type")
        
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(filepath)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting API server on http://localhost:8000")
    print("📖 API docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
