"""
Machine Learning model training module.
Trains a Logistic Regression model for predicting user success probability.
"""
import os
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.synthetic_data import prepare_training_data


def train_model(db: Session, save_path: str = "models/logistic_regression_model.joblib"):
    """
    Train Logistic Regression model on real and synthetic data.
    
    Args:
        db: Database session
        save_path: Path to save the trained model
    
    Returns:
        Trained model and training metrics
    """
    print("Preparing training data...")
    X, y = prepare_training_data(db, include_real_data=True)
    
    if len(X) == 0:
        raise ValueError("No training data available. Please ensure questions are loaded in database.")
    
    print(f"Training on {len(X)} samples...")
    
    # Split data for evaluation
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Logistic Regression model
    # Using higher max_iter and C=1.0 (default regularization)
    model = LogisticRegression(
        max_iter=1000,
        random_state=42,
        solver='lbfgs'  # Good for small datasets
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Create models directory if it doesn't exist
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    # Save model
    joblib.dump(model, save_path)
    print(f"\nModel saved to {save_path}")
    
    return model, {
        'accuracy': accuracy,
        'train_samples': len(X_train),
        'test_samples': len(X_test),
        'features': X.shape[1]
    }


def load_model(model_path: str = "models/logistic_regression_model.joblib"):
    """
    Load a trained model from disk.
    
    Args:
        model_path: Path to saved model
    
    Returns:
        Loaded model or None if file doesn't exist
    """
    if not os.path.exists(model_path):
        return None
    return joblib.load(model_path)


if __name__ == "__main__":
    # Train model when run directly
    db = SessionLocal()
    try:
        train_model(db)
    finally:
        db.close()

