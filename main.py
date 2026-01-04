"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.init_db import init_database as init_db
from app.routers import auth, assessment
from app.auth import get_current_user
from app import models
import os

# Initialize FastAPI app
app = FastAPI(
    title="IntelliPrep - AI-Based Adaptive Assessment Platform",
    description="College-level project: Adaptive assessment using ML",
    version="1.0.0"
)

# Setup templates
templates = Jinja2Templates(directory="templates")

# Setup static files
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Inject templates into routers to avoid circular imports
auth.set_templates(templates)
assessment.set_templates(templates)

# Include routers
app.include_router(auth.router)
app.include_router(assessment.router)


def get_user_from_token(request: Request, db: Session):
    """Get current user from cookie token."""
    token = request.cookies.get("access_token")
    if not token:
        return None
    try:
        return get_current_user(token, db)
    except:
        return None


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    print("Database initialized.")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """User dashboard."""
    user = get_user_from_token(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    
    # Get user statistics
    attempts = db.query(models.Attempt).filter(models.Attempt.user_id == user.id).all()
    total_attempts = len(attempts)
    correct_attempts = sum(1 for a in attempts if a.is_correct)
    accuracy = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0
    
    # Get attempted questions
    attempted_question_ids = [a.question_id for a in attempts]
    
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "total_attempts": total_attempts,
            "correct_attempts": correct_attempts,
            "accuracy": round(accuracy, 2),
            "attempted_count": len(set(attempted_question_ids))
        }
    )


@app.get("/admin/train-model")
async def train_model_endpoint(db: Session = Depends(get_db)):
    """Admin endpoint to train the ML model."""
    try:
        from app.ml_train import train_model
        model, metrics = train_model(db)
        return {
            "status": "success",
            "message": "Model trained successfully",
            "metrics": metrics
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

