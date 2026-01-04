"""
Assessment routes: diagnostic test and adaptive assessment.
"""
from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.auth import get_current_user
from app.adaptive_logic import select_diagnostic_questions, select_next_adaptive_question
from app.feature_engineering import compute_user_features
import time
from datetime import datetime

router = APIRouter(prefix="/assessment", tags=["assessment"])

# Templates will be injected from main app
templates = None


def set_templates(template_env):
    """Set templates from main app to avoid circular imports."""
    global templates
    templates = template_env


def get_user_from_token(request: Request, db: Session):
    """Get current user from cookie token."""
    token = request.cookies.get("access_token")
    if not token:
        return None
    return get_current_user(token, db)


@router.get("/diagnostic/start", response_class=HTMLResponse)
async def start_diagnostic(request: Request, db: Session = Depends(get_db)):
    """Start diagnostic test."""
    user = get_user_from_token(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    
    # Check if user already completed diagnostic
    existing_attempts = db.query(models.Attempt).filter(
        models.Attempt.user_id == user.id
    ).count()
    
    if existing_attempts > 0:
        # Already started - redirect to adaptive mode
        return RedirectResponse(url="/assessment/adaptive", status_code=303)
    
    # Select diagnostic questions
    diagnostic_questions = select_diagnostic_questions(db, num_questions=5)
    
    if not diagnostic_questions:
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "error": "No questions available in database"}
        )
    
    # Store diagnostic questions in session (simple approach: use first question)
    # In a real app, you'd use FastAPI sessions or Redis
    return templates.TemplateResponse(
        "diagnostic.html",
        {
            "request": request,
            "question": diagnostic_questions[0],
            "question_index": 0,
            "total_questions": len(diagnostic_questions),
            "diagnostic_question_ids": [q.id for q in diagnostic_questions]
        }
    )


@router.post("/diagnostic/answer")
async def submit_diagnostic_answer(
    request: Request,
    question_id: int = Form(...),
    user_answer: str = Form(...),
    time_taken: float = Form(...),
    question_index: int = Form(...),
    total_questions: int = Form(...),
    diagnostic_question_ids: str = Form(...),  # Comma-separated IDs
    db: Session = Depends(get_db)
):
    """Submit answer for diagnostic question."""
    user = get_user_from_token(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    
    # Get question
    question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not question:
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "error": "Question not found"}
        )
    
    # Check if answer is correct
    is_correct = (user_answer.upper() == question.correct_answer.upper())
    
    # Get current attempt number
    attempt_no = db.query(models.Attempt).filter(
        models.Attempt.user_id == user.id
    ).count() + 1
    
    # Save attempt
    attempt = models.Attempt(
        user_id=user.id,
        question_id=question_id,
        attempt_no=attempt_no,
        user_answer=user_answer.upper(),
        is_correct=is_correct,
        time_taken=time_taken,
        timestamp=datetime.utcnow()
    )
    db.add(attempt)
    db.commit()
    
    # Parse diagnostic question IDs
    question_ids = [int(id) for id in diagnostic_question_ids.split(",")]
    next_index = question_index + 1
    
    # Check if more diagnostic questions remain
    if next_index < total_questions:
        next_question_id = question_ids[next_index]
        next_question = db.query(models.Question).filter(
            models.Question.id == next_question_id
        ).first()
        
        return templates.TemplateResponse(
            "diagnostic.html",
            {
                "request": request,
                "question": next_question,
                "question_index": next_index,
                "total_questions": total_questions,
                "diagnostic_question_ids": diagnostic_question_ids,
                "feedback": "Correct!" if is_correct else "Incorrect. The correct answer is " + question.correct_answer
            }
        )
    else:
        # Diagnostic complete - redirect to adaptive mode
        return RedirectResponse(url="/assessment/adaptive", status_code=303)


@router.get("/adaptive", response_class=HTMLResponse)
async def start_adaptive(request: Request, db: Session = Depends(get_db)):
    """Start adaptive assessment."""
    user = get_user_from_token(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    
    # Check if user has completed diagnostic
    attempt_count = db.query(models.Attempt).filter(
        models.Attempt.user_id == user.id
    ).count()
    
    if attempt_count == 0:
        # Redirect to diagnostic first
        return RedirectResponse(url="/assessment/diagnostic/start", status_code=303)
    
    # Get attempted question IDs
    attempted_questions = db.query(models.Attempt.question_id).filter(
        models.Attempt.user_id == user.id
    ).all()
    attempted_question_ids = [q[0] for q in attempted_questions]
    
    # Select next adaptive question
    next_question = select_next_adaptive_question(db, user.id, attempted_question_ids)
    
    if not next_question:
        # All questions attempted
        return templates.TemplateResponse(
            "assessment_complete.html",
            {"request": request, "message": "You have completed all available questions!"}
        )
    
    return templates.TemplateResponse(
        "adaptive.html",
        {
            "request": request,
            "question": next_question,
            "attempt_no": attempt_count + 1
        }
    )


@router.post("/adaptive/answer")
async def submit_adaptive_answer(
    request: Request,
    question_id: int = Form(...),
    user_answer: str = Form(...),
    time_taken: float = Form(...),
    db: Session = Depends(get_db)
):
    """Submit answer for adaptive question."""
    user = get_user_from_token(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    
    # Get question
    question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not question:
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "error": "Question not found"}
        )
    
    # Check if answer is correct
    is_correct = (user_answer.upper() == question.correct_answer.upper())
    
    # Get current attempt number
    attempt_no = db.query(models.Attempt).filter(
        models.Attempt.user_id == user.id
    ).count() + 1
    
    # Save attempt
    attempt = models.Attempt(
        user_id=user.id,
        question_id=question_id,
        attempt_no=attempt_no,
        user_answer=user_answer.upper(),
        is_correct=is_correct,
        time_taken=time_taken,
        timestamp=datetime.utcnow()
    )
    db.add(attempt)
    db.commit()
    
    # Get attempted question IDs for next selection
    attempted_questions = db.query(models.Attempt.question_id).filter(
        models.Attempt.user_id == user.id
    ).all()
    attempted_question_ids = [q[0] for q in attempted_questions]
    
    # Select next adaptive question
    next_question = select_next_adaptive_question(db, user.id, attempted_question_ids)
    
    if not next_question:
        # All questions attempted
        return templates.TemplateResponse(
            "assessment_complete.html",
            {
                "request": request,
                "message": "Assessment complete!",
                "feedback": "Correct!" if is_correct else f"Incorrect. The correct answer is {question.correct_answer}"
            }
        )
    
    # Return next question with HTMX
    return templates.TemplateResponse(
        "adaptive_question_fragment.html",
        {
            "request": request,
            "question": next_question,
            "attempt_no": attempt_no + 1,
            "feedback": "Correct!" if is_correct else f"Incorrect. The correct answer is {question.correct_answer}"
        }
    )

