"""
Feature engineering module for ML model.
Computes features from user attempt history and question metadata.
"""
import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from app import models


def compute_user_features(db: Session, user_id: int, question_id: int = None):
    """
    Compute engineered features for a user-question pair.
    
    Features computed:
    1. User accuracy by topic (for the question's topic)
    2. User average time by topic (for the question's topic)
    3. User accuracy by difficulty (for the question's difficulty)
    4. User overall accuracy
    5. User average time overall
    6. Encoded question difficulty (Easy=0, Medium=1, Hard=2)
    7. Encoded question domain (Aptitude=0, Technical=1)
    8. Number of previous attempts by user
    
    Args:
        db: Database session
        user_id: User ID
        question_id: Question ID (optional, if None, computes general user stats)
    
    Returns:
        Dictionary of feature values
    """
    # Get all attempts by this user
    user_attempts = db.query(models.Attempt).filter(
        models.Attempt.user_id == user_id
    ).all()
    
    if not user_attempts:
        # New user - return default features
        return {
            'user_accuracy_topic': 0.5,
            'user_avg_time_topic': 30.0,
            'user_accuracy_difficulty': 0.5,
            'user_overall_accuracy': 0.5,
            'user_avg_time_overall': 30.0,
            'question_difficulty_encoded': 1,  # Default to Medium
            'question_domain_encoded': 0,  # Default to Aptitude
            'num_previous_attempts': 0
        }
    
    # Convert to DataFrame for easier processing
    attempts_data = []
    for attempt in user_attempts:
        question = db.query(models.Question).filter(
            models.Question.id == attempt.question_id
        ).first()
        attempts_data.append({
            'is_correct': attempt.is_correct,
            'time_taken': attempt.time_taken,
            'topic': question.topic,
            'difficulty': question.difficulty,
            'domain': question.domain
        })
    
    df = pd.DataFrame(attempts_data)
    
    # Initialize default features
    features = {
        'user_accuracy_topic': 0.5,
        'user_avg_time_topic': 30.0,
        'user_accuracy_difficulty': 0.5,
        'user_overall_accuracy': df['is_correct'].mean() if len(df) > 0 else 0.5,
        'user_avg_time_overall': df['time_taken'].mean() if len(df) > 0 else 30.0,
        'num_previous_attempts': len(user_attempts)
    }
    
    # Get question metadata if provided
    if question_id:
        question = db.query(models.Question).filter(
            models.Question.id == question_id
        ).first()
        if question:
            question_topic = question.topic
            question_difficulty = question.difficulty
            question_domain = question.domain
            
            # Encode difficulty (Easy=0, Medium=1, Hard=2)
            difficulty_map = {'Easy': 0, 'Medium': 1, 'Hard': 2}
            features['question_difficulty_encoded'] = difficulty_map.get(question_difficulty, 1)
            
            # Encode domain (Aptitude=0, Technical=1)
            domain_map = {'Aptitude': 0, 'Technical': 1}
            features['question_domain_encoded'] = domain_map.get(question_domain, 0)
            
            # Compute topic-specific features
            topic_attempts = df[df['topic'] == question_topic]
            if len(topic_attempts) > 0:
                features['user_accuracy_topic'] = topic_attempts['is_correct'].mean()
                features['user_avg_time_topic'] = topic_attempts['time_taken'].mean()
            
            # Compute difficulty-specific features
            difficulty_attempts = df[df['difficulty'] == question_difficulty]
            if len(difficulty_attempts) > 0:
                features['user_accuracy_difficulty'] = difficulty_attempts['is_correct'].mean()
    
    return features


def create_feature_vector(features_dict: dict) -> np.ndarray:
    """
    Convert features dictionary to numpy array for ML model.
    
    Feature order:
    1. user_accuracy_topic
    2. user_avg_time_topic
    3. user_accuracy_difficulty
    4. user_overall_accuracy
    5. user_avg_time_overall
    6. question_difficulty_encoded
    7. question_domain_encoded
    8. num_previous_attempts
    """
    feature_order = [
        'user_accuracy_topic',
        'user_avg_time_topic',
        'user_accuracy_difficulty',
        'user_overall_accuracy',
        'user_avg_time_overall',
        'question_difficulty_encoded',
        'question_domain_encoded',
        'num_previous_attempts'
    ]
    
    return np.array([features_dict.get(f, 0.0) for f in feature_order])

