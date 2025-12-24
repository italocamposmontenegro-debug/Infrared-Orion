import numpy as np
import pandas as pd
import os

def generate_synthetic_data(n_samples=1000):
    """
    Generates synthetic video-level features for GMA classification.
    Classes:
    0: Normal (Variable, smooth, independent limb movements)
    1: Risk (Cramped-Synchronized or Hypokinetic)
    """
    np.random.seed(42)
    
    data = []
    
    # --- Generate NORMAL samples (Class 0) ---
    # Characteristics: Moderate-High QoM, High Variability, Low Symmetry (High Diff), Low Jerk
    n_normal = n_samples // 2
    
    for _ in range(n_normal):
        mean_qom = np.random.normal(loc=0.5, scale=0.1)
        std_qom = np.random.normal(loc=0.2, scale=0.05) # High variability
        mean_jerk = np.random.normal(loc=0.1, scale=0.02) # Smooth
        mean_symmetry = np.random.normal(loc=0.3, scale=0.05) # Asymmetric (High diff)
        
        data.append({
            'mean_qom': max(0, mean_qom),
            'std_qom': max(0, std_qom),
            'mean_jerk': max(0, mean_jerk),
            'mean_symmetry': max(0, mean_symmetry),
            'label': 0
        })
        
    # --- Generate RISK samples (Class 1) ---
    n_risk = n_samples - n_normal
    
    # Subtype A: Cramped-Synchronized (Rigid, Synchronous, Jerky)
    n_cramped = n_risk // 2
    for _ in range(n_cramped):
        mean_qom = np.random.normal(loc=0.4, scale=0.1)
        std_qom = np.random.normal(loc=0.05, scale=0.02) # Low variability (repetitive)
        mean_jerk = np.random.normal(loc=0.3, scale=0.05) # Jerky
        mean_symmetry = np.random.normal(loc=0.05, scale=0.02) # Very Symmetric (Low diff)
        
        data.append({
            'mean_qom': max(0, mean_qom),
            'std_qom': max(0, std_qom),
            'mean_jerk': max(0, mean_jerk),
            'mean_symmetry': max(0, mean_symmetry),
            'label': 1
        })
        
    # Subtype B: Hypokinesis (Very little movement)
    n_hypo = n_risk - n_cramped
    for _ in range(n_hypo):
        mean_qom = np.random.normal(loc=0.05, scale=0.02) # Very low QoM
        std_qom = np.random.normal(loc=0.01, scale=0.005)
        mean_jerk = np.random.normal(loc=0.05, scale=0.01)
        mean_symmetry = np.random.normal(loc=0.1, scale=0.05) # Irrelevant but low
        
        data.append({
            'mean_qom': max(0, mean_qom),
            'std_qom': max(0, std_qom),
            'mean_jerk': max(0, mean_jerk),
            'mean_symmetry': max(0, mean_symmetry),
            'label': 1
        })
        
    df = pd.DataFrame(data)
    
    # Shuffle
    df = df.sample(frac=1).reset_index(drop=True)
    
    output_path = 'data/processed/synthetic_dataset.csv'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated {n_samples} synthetic samples at {output_path}")
    return df

if __name__ == "__main__":
    generate_synthetic_data()
