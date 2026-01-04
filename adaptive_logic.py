"""
Adaptive question selection logic.
Selects next question based on ML predictions and adaptive algorithm.
"""
from sqlalchemy.orm import Session
from app import models
from app.ml_inference import predict_for_user_question
import random


def select_next_adaptive_question(db: Session, user_id: int, attempted_question_ids: list) -> models.Question:
    """
    Select next question using adaptive algorithm.
    
    Algorithm:
    1. Get all unanswered questions
    2. For each question, predict success probability using ML model
    3. Select question with probability in target range (0.4-0.7)
    4. If no question in range, select closest to 0.5 (moderate difficulty)
    
    Args:
        db: Database session
        user_id: User ID
        attempted_question_ids: List of question IDs already attempted
    
    Returns:
        Selected Question object
    """
    # Get all questions
    all_questions = db.query(models.Question).all()
    
    # Filter out already attempted questions
    unanswered_questions = [q for q in all_questions if q.id not in attempted_question_ids]
    
    if not unanswered_questions:
        # All questions attempted - return random question (or handle completion)
        return random.choice(all_questions) if all_questions else None
    
    # Predict success probability for each unanswered question
    question_probabilities = []
    for question in unanswered_questions:
        try:
            prob = predict_for_user_question(db, user_id, question.id)
            question_probabilities.append((question, prob))
        except Exception as e:
            # If prediction fails, use default probability
            print(f"Prediction failed for question {question.id}: {e}")
            question_probabilities.append((question, 0.5))
    
    # Target range: 0.4-0.7 (moderate difficulty for adaptive learning)
    TARGET_MIN = 0.4
    TARGET_MAX = 0.7
    IDEAL_PROB = 0.55  # Slightly above 0.5 for slight challenge
    
    # Find questions in target range
    in_range = [(q, p) for q, p in question_probabilities if TARGET_MIN <= p <= TARGET_MAX]
    
    if in_range:
        # Select randomly from questions in target range
        selected_question, selected_prob = random.choice(in_range)
    else:
        # No questions in range - select closest to ideal probability
        selected_question, selected_prob = min(
            question_probabilities,
            key=lambda x: abs(x[1] - IDEAL_PROB)
        )
    
    return selected_question


def select_diagnostic_questions(db: Session, num_questions: int = 5) -> list:
    """
    Select questions for initial diagnostic test.
    Selects a mix of difficulties and domains.
    
    Args:
        db: Database session
        num_questions: Number of questions to select
    
    Returns:
        List of Question objects
    """
    all_questions = db.query(models.Question).all()
    
    if len(all_questions) <= num_questions:
        return all_questions
    
    # Try to get a balanced mix
    easy = [q for q in all_questions if q.difficulty == 'Easy']
    medium = [q for q in all_questions if q.difficulty == 'Medium']
    hard = [q for q in all_questions if q.difficulty == 'Hard']
    
    selected = []
    
    # Try to get at least one of each difficulty if possible
    if easy:
        selected.append(random.choice(easy))
    if medium:
        selected.append(random.choice(medium))
    if hard:
        selected.append(random.choice(hard))
    
    # Fill remaining slots randomly
    remaining = [q for q in all_questions if q not in selected]
    while len(selected) < num_questions and remaining:
        q = random.choice(remaining)
        selected.append(q)
        remaining.remove(q)
    
    # Shuffle for randomness
    random.shuffle(selected)
    return selected[:num_questions]

