import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from synthetic_data import generate_synthetic_data

def train_model():
    # 1. Train V1 on Synthetic Data
    print("--- Training V1 on Synthetic Data ---")
    df_synth = generate_synthetic_data(n_samples=2000)
    
    X_synth = df_synth.drop('label', axis=1)
    y_synth = df_synth['label']
    
    X_train, X_test, y_train, y_test = train_test_split(X_synth, y_synth, test_size=0.2, random_state=42)
    
    clf_v1 = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_v1.fit(X_train, y_train)
    
    # Evaluate V1 on Synthetic
    print("V1 Synthetic Accuracy:", accuracy_score(y_test, clf_v1.predict(X_test)))
    
    # 2. Validate V1 on Real Data
    real_csv = 'data/processed/real_dataset.csv'
    if os.path.exists(real_csv):
        print("\n--- Validating V1 on Real Data ---")
        df_real = pd.read_csv(real_csv)
        
        # Drop filename col
        X_real = df_real.drop(['label', 'filename'], axis=1)
        y_real = df_real['label']
        
        y_pred_real = clf_v1.predict(X_real)
        print("V1 Real Data Accuracy:", accuracy_score(y_real, y_pred_real))
        print(classification_report(y_real, y_pred_real, target_names=['Normal', 'Risk'], zero_division=0))
        
        # 3. Train V2 on Mixed Data (Synthetic + Real)
        print("\n--- Training V2 on Mixed Data (Synthetic + Real) ---")
        # Oversample real data to make it matter
        df_real_oversampled = pd.concat([df_real] * 50, ignore_index=True)
        df_real_oversampled = df_real_oversampled.drop('filename', axis=1)
        
        df_mixed = pd.concat([df_synth, df_real_oversampled], ignore_index=True)
        
        X_mixed = df_mixed.drop('label', axis=1)
        y_mixed = df_mixed['label']
        
        clf_v2 = RandomForestClassifier(n_estimators=100, random_state=42)
        clf_v2.fit(X_mixed, y_mixed)
        
        # Save V2
        model_path = 'data/models/gma_rf_v2.pkl'
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        joblib.dump(clf_v2, model_path)
        print(f"Model V2 saved to {model_path}")
        
        # Feature Importance V2
        print("\nV2 Feature Importances:")
        for name, imp in zip(X_mixed.columns, clf_v2.feature_importances_):
            print(f"{name}: {imp:.4f}")
            
    else:
        print("Real dataset not found. Skipping V2 training.")
        # Save V1 as fallback
        joblib.dump(clf_v1, 'data/models/gma_rf_v1.pkl')

if __name__ == "__main__":
    train_model()
