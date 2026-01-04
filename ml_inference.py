"""
Machine Learning inference module.
Uses trained model to predict success probability for user-question pairs.
"""
import os
import joblib
import numpy as np
from app.feature_engineering import compute_user_features, create_feature_vector
from app.ml_train import load_model

# Global model instance (lazy loaded)
_model = None
MODEL_PATH = "models/logistic_regression_model.joblib"


def get_model():
    """
    Get or load the ML model (singleton pattern).
    
    Returns:
        Trained Logistic Regression model
    """
    global _model
    if _model is None:
        _model = load_model(MODEL_PATH)
        if _model is None:
            raise ValueError(
                f"Model not found at {MODEL_PATH}. "
                "Please train the model first using app.ml_train.train_model()"
            )
    return _model


def predict_success_probability(user_features: np.ndarray) -> float:
    """
    Predict the probability that a user will answer a question correctly.
    
    Args:
        user_features: Feature vector (8 features) as numpy array
    
    Returns:
        Probability between 0 and 1
    """
    model = get_model()
    
    # Reshape if needed (single sample)
    if user_features.ndim == 1:
        user_features = user_features.reshape(1, -1)
    
    # Predict probability
    # predict_proba returns [prob_class_0, prob_class_1]
    # We want prob_class_1 (correct answer)
    probabilities = model.predict_proba(user_features)
    return float(probabilities[0][1])


def predict_for_user_question(db, user_id: int, question_id: int) -> float:
    """
    Convenience function to compute features and predict for a user-question pair.
    
    Args:
        db: Database session
        user_id: User ID
        question_id: Question ID
    
    Returns:
        Success probability (0-1)
    """
    features = compute_user_features(db, user_id, question_id)
    feature_vector = create_feature_vector(features)
    return predict_success_probability(feature_vector)

