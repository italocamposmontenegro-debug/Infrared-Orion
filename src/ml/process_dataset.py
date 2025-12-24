import os
import cv2
import numpy as np
import pandas as pd
from ultralytics import YOLO
import sys

# Add src to path to import features
sys.path.append(os.path.join(os.getcwd(), 'src'))
from pipeline.features import FeatureExtractor

def process_dataset():
    base_dir = "data/raw/real"
    output_csv = "data/processed/real_dataset.csv"
    
    model = YOLO('yolov8n-pose.pt')
    extractor = FeatureExtractor(fps=30) # Assuming 30fps for simplicity
    
    dataset = []
    
    categories = {'normal': 0, 'risk': 1}
    
    for category, label in categories.items():
        dir_path = os.path.join(base_dir, category)
        if not os.path.exists(dir_path):
            continue
            
        for fname in os.listdir(dir_path):
            if not fname.endswith('.mp4'):
                continue
                
            video_path = os.path.join(dir_path, fname)
            print(f"Processing {category}/{fname}...")
            
            cap = cv2.VideoCapture(video_path)
            keypoints_history = []
            frame_count = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                if frame_count > 300: # Limit to 10 seconds for speed
                    break
                
                # Inference
                results = model(frame, verbose=False)
                
                if results[0].keypoints is not None and results[0].keypoints.xy.numel() > 0:
                    kps = results[0].keypoints.xy[0].cpu().numpy()
                    keypoints_history.append(kps)
                else:
                    keypoints_history.append(np.zeros((17, 2)))
            
            cap.release()
            
            if not keypoints_history:
                print(f"Warning: No keypoints found in {fname}")
                continue
                
            # Extract Features
            df_features = extractor.extract_features(keypoints_history)
            
            # Aggregate
            # Calculate mean symmetry from arm and leg diffs
            avg_symmetry_diff = (df_features['arm_symmetry_diff'].mean() + df_features['leg_symmetry_diff'].mean()) / 2
            
            jerk_cols = [c for c in df_features.columns if 'jerk' in c]
            avg_jerk = df_features[jerk_cols].mean().mean()
            
            sample = {
                'filename': fname,
                'mean_qom': df_features['total_qom'].mean(),
                'std_qom': df_features['total_qom'].std(),
                'mean_jerk': avg_jerk,
                'mean_symmetry': avg_symmetry_diff,
                'label': label
            }
            dataset.append(sample)
            
    df = pd.DataFrame(dataset)
    df.to_csv(output_csv, index=False)
    print(f"\nSaved real dataset to {output_csv}")
    print(df)

if __name__ == "__main__":
    process_dataset()
