"""
Synthetic data generation for ML model training.
Generates realistic user attempt data based on question difficulty and user skill level.
"""
import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from app import models
from app.feature_engineering import compute_user_features, create_feature_vector


def generate_synthetic_attempts(db: Session, num_users: int = 50):
    """
    Generate synthetic attempt data for training.
    
    Creates three types of users:
    - Weak users: 30-40% accuracy, struggle with hard questions
    - Average users: 50-65% accuracy, balanced performance
    - Strong users: 70-85% accuracy, excel at all difficulties
    
    Args:
        db: Database session
        num_users: Number of synthetic users to generate
    
    Returns:
        List of synthetic attempt records ready for feature engineering
    """
    # Get all questions from database
    questions = db.query(models.Question).all()
    if not questions:
        return []
    
    synthetic_attempts = []
    np.random.seed(42)  # For reproducibility
    
    # Question difficulty mapping
    difficulty_map = {'Easy': 0, 'Medium': 1, 'Hard': 2}
    
    for user_idx in range(num_users):
        # Determine user skill level (0=weak, 1=average, 2=strong)
        skill_distribution = [0.3, 0.4, 0.3]  # 30% weak, 40% average, 30% strong
        user_skill = np.random.choice([0, 1, 2], p=skill_distribution)
        
        # Base accuracy by difficulty level for each skill type
        if user_skill == 0:  # Weak user
            base_accuracies = {'Easy': 0.45, 'Medium': 0.30, 'Hard': 0.20}
            avg_time_multiplier = 1.5  # Takes longer
        elif user_skill == 1:  # Average user
            base_accuracies = {'Easy': 0.70, 'Medium': 0.55, 'Hard': 0.40}
            avg_time_multiplier = 1.0
        else:  # Strong user
            base_accuracies = {'Easy': 0.90, 'Medium': 0.75, 'Hard': 0.65}
            avg_time_multiplier = 0.7  # Faster
        
        # Select random subset of questions (20-40 per user)
        num_questions = np.random.randint(20, 41)
        selected_questions = np.random.choice(questions, size=min(num_questions, len(questions)), replace=False)
        
        # Simulate attempts
        for attempt_no, question in enumerate(selected_questions, start=1):
            difficulty = question.difficulty
            base_accuracy = base_accuracies.get(difficulty, 0.5)
            
            # Add some randomness to accuracy (±0.1)
            success_probability = np.clip(base_accuracy + np.random.uniform(-0.1, 0.1), 0.1, 0.95)
            is_correct = np.random.random() < success_probability
            
            # Simulate time taken (in seconds)
            # Base times: Easy=20s, Medium=40s, Hard=60s
            base_times = {'Easy': 20, 'Medium': 40, 'Hard': 60}
            base_time = base_times.get(difficulty, 30)
            time_taken = np.random.normal(
                base_time * avg_time_multiplier,
                base_time * 0.3  # 30% standard deviation
            )
            time_taken = max(5, time_taken)  # Minimum 5 seconds
            
            # Select user answer (if correct, choose correct answer; otherwise random)
            if is_correct:
                user_answer = question.correct_answer
            else:
                options = ['A', 'B', 'C', 'D']
                options.remove(question.correct_answer)
                user_answer = np.random.choice(options)
            
            synthetic_attempts.append({
                'user_id': f'synthetic_{user_idx}',
                'question_id': question.id,
                'attempt_no': attempt_no,
                'user_answer': user_answer,
                'is_correct': is_correct,
                'time_taken': time_taken,
                'question': question
            })
    
    return synthetic_attempts


def prepare_training_data(db: Session, include_real_data: bool = True):
    """
    Prepare training dataset from real and synthetic data.
    
    Args:
        db: Database session
        include_real_data: Whether to include real user attempts
    
    Returns:
        Tuple of (X_features, y_labels) as numpy arrays
    """
    X_list = []
    y_list = []
    
    # Collect real data
    if include_real_data:
        real_attempts = db.query(models.Attempt).all()
        for attempt in real_attempts:
            features = compute_user_features(db, attempt.user_id, attempt.question_id)
            # For real data, we need to compute features BEFORE this attempt
            # So we exclude the current attempt when computing features
            # (Simple approach: compute features from previous attempts only)
            previous_attempts = db.query(models.Attempt).filter(
                models.Attempt.user_id == attempt.user_id,
                models.Attempt.attempt_no < attempt.attempt_no
            ).all()
            
            if len(previous_attempts) > 0:
                features = compute_user_features(db, attempt.user_id, attempt.question_id)
                feature_vector = create_feature_vector(features)
                X_list.append(feature_vector)
                y_list.append(1 if attempt.is_correct else 0)
    
    # Generate and process synthetic data
    synthetic_attempts = generate_synthetic_attempts(db, num_users=50)
    
    # Process synthetic attempts (simulate sequential feature computation)
    for user_idx in range(50):
        user_attempts = [a for a in synthetic_attempts if a['user_id'] == f'synthetic_{user_idx}']
        user_attempts.sort(key=lambda x: x['attempt_no'])
        
        for attempt in user_attempts:
            question = attempt['question']
            # For synthetic data, compute features based on previous attempts
            previous_attempts_for_user = [
                a for a in user_attempts 
                if a['attempt_no'] < attempt['attempt_no']
            ]
            
            # Compute features (simplified - using synthetic attempt structure)
            features = _compute_synthetic_features(
                previous_attempts_for_user,
                question,
                len(previous_attempts_for_user)
            )
            feature_vector = create_feature_vector(features)
            X_list.append(feature_vector)
            y_list.append(1 if attempt['is_correct'] else 0)
    
    if len(X_list) == 0:
        return np.array([]), np.array([])
    
    return np.array(X_list), np.array(y_list)


def _compute_synthetic_features(previous_attempts, question, attempt_count):
    """
    Helper function to compute features from synthetic attempt history.
    """
    if not previous_attempts:
        return {
            'user_accuracy_topic': 0.5,
            'user_avg_time_topic': 30.0,
            'user_accuracy_difficulty': 0.5,
            'user_overall_accuracy': 0.5,
            'user_avg_time_overall': 30.0,
            'question_difficulty_encoded': {'Easy': 0, 'Medium': 1, 'Hard': 2}.get(question.difficulty, 1),
            'question_domain_encoded': {'Aptitude': 0, 'Technical': 1}.get(question.domain, 0),
            'num_previous_attempts': 0
        }
    
    df = pd.DataFrame([{
        'is_correct': a['is_correct'],
        'time_taken': a['time_taken'],
        'topic': a['question'].topic,
        'difficulty': a['question'].difficulty
    } for a in previous_attempts])
    
    features = {
        'user_overall_accuracy': df['is_correct'].mean(),
        'user_avg_time_overall': df['time_taken'].mean(),
        'num_previous_attempts': attempt_count,
        'question_difficulty_encoded': {'Easy': 0, 'Medium': 1, 'Hard': 2}.get(question.difficulty, 1),
        'question_domain_encoded': {'Aptitude': 0, 'Technical': 1}.get(question.domain, 0)
    }
    
    # Topic-specific
    topic_attempts = df[df['topic'] == question.topic]
    features['user_accuracy_topic'] = topic_attempts['is_correct'].mean() if len(topic_attempts) > 0 else 0.5
    features['user_avg_time_topic'] = topic_attempts['time_taken'].mean() if len(topic_attempts) > 0 else 30.0
    
    # Difficulty-specific
    difficulty_attempts = df[df['difficulty'] == question.difficulty]
    features['user_accuracy_difficulty'] = difficulty_attempts['is_correct'].mean() if len(difficulty_attempts) > 0 else 0.5
    
    return features

