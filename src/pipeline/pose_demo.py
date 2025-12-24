import cv2
import numpy as np
import sys
import os
import joblib
import pandas as pd
from ultralytics import YOLO
import matplotlib.pyplot as plt
from features import FeatureExtractor

def process_video(input_path, output_video_path, output_csv_path, output_plot_path, max_frames=None):
    print(f"Processing {input_path} with YOLOv8-pose...")
    
    # Load a pretrained YOLOv8n-pose model
    model = YOLO('yolov8n-pose.pt') 

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"Error: Could not open video {input_path}")
        return

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    # Define codec and create VideoWriter
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

    frame_count = 0
    keypoints_history = []
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        if max_frames and frame_count >= max_frames:
            print(f"Reached max_frames ({max_frames}). Stopping...")
            break

        frame_count += 1
        
        # Run inference
        results = model(frame, verbose=False)
        
        # Extract keypoints
        # result.keypoints.xy is (1, 17, 2) tensor
        if results[0].keypoints is not None and results[0].keypoints.xy.numel() > 0:
            kps = results[0].keypoints.xy[0].cpu().numpy() # Take first person
            keypoints_history.append(kps)
        else:
            # If no detection, append zeros or last known? 
            # For now, append zeros to maintain frame alignment
            keypoints_history.append(np.zeros((17, 2)))

        # Visualize results on the frame
        annotated_frame = results[0].plot()
        out.write(annotated_frame)
        
        if frame_count % 100 == 0:
            print(f"Processed {frame_count} frames...")

    cap.release()
    out.release()
    print(f"Video processing done! Saved to {output_video_path}")
    
    # --- Feature Extraction ---
    print("Extracting features...")
    extractor = FeatureExtractor(fps=fps)
    df_features = extractor.extract_features(keypoints_history)
    
    # Save to CSV
    df_features.to_csv(output_csv_path, index=False)
    print(f"Features saved to {output_csv_path}")
    
    # --- Plotting ---
    print("Generating plot...")
    plt.figure(figsize=(12, 6))
    plt.plot(df_features['frame'] / fps, df_features['total_qom'], label='Total Quantity of Motion', color='blue')
    plt.plot(df_features['frame'] / fps, df_features['left_wrist_jerk'], label='Left Wrist Jerk', color='red', alpha=0.5)
    plt.title('GMA Metrics: Quantity of Motion & Jerk')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Magnitude (Normalized Units)')
    plt.legend()
    plt.grid(True)
    plt.savefig(output_plot_path)
    print(f"Plot saved to {output_plot_path}")
    
    # --- Inference (Risk Prediction) ---
    model_path = 'data/models/gma_rf_v2.pkl'
    if os.path.exists(model_path):
        print("Running Risk Prediction...")
        clf = joblib.load(model_path)
        
        # Aggregate features for the whole video
        # We need: mean_qom, std_qom, mean_jerk, mean_symmetry
        
        # Calculate mean symmetry from arm and leg diffs (lower diff = higher symmetry, but our model expects 'symmetry' feature)
        # In synthetic data: mean_symmetry was generated.
        # Let's map our extracted features to the model's expected features.
        
        # Synthetic 'mean_symmetry' was defined as "Asymmetric (High diff)" for Normal.
        # So 'mean_symmetry' in synthetic data actually represents 'Asymmetry' or 'Difference'.
        # Let's use the average of arm and leg diffs.
        
        avg_symmetry_diff = (df_features['arm_symmetry_diff'].mean() + df_features['leg_symmetry_diff'].mean()) / 2
        
        # Calculate aggregated metrics
        # We need to calculate 'mean_jerk' from all limbs
        jerk_cols = [c for c in df_features.columns if 'jerk' in c]
        avg_jerk = df_features[jerk_cols].mean().mean() # Mean over time and limbs
        
        video_features = pd.DataFrame([{
            'mean_qom': df_features['total_qom'].mean(),
            'std_qom': df_features['total_qom'].std(),
            'mean_jerk': avg_jerk,
            'mean_symmetry': avg_symmetry_diff
        }])
        
        # Predict
        prediction = clf.predict(video_features)[0]
        probability = clf.predict_proba(video_features)[0][1] # Probability of Class 1 (Risk)
        
        label = "RISK" if prediction == 1 else "NORMAL"
        print(f"\n>>> PREDICTION: {label} (Risk Probability: {probability:.2f})")
        print(f"    Metrics: QoM={video_features['mean_qom'][0]:.3f}, Std={video_features['std_qom'][0]:.3f}, Jerk={video_features['mean_jerk'][0]:.3f}, Asym={video_features['mean_symmetry'][0]:.3f}\n")
        
    else:
        print(f"Warning: Model not found at {model_path}. Skipping inference.")

if __name__ == "__main__":
    input_video = "data/raw/sample_01.mp4"
    output_video = "data/processed/sample_01_annotated.mp4"
    output_csv = "data/processed/sample_01_features.csv"
    output_plot = "data/processed/sample_01_plot.png"
    
    if not os.path.exists(input_video):
        print(f"Error: Input file {input_video} not found.")
        sys.exit(1)
        
    process_video(input_video, output_video, output_csv, output_plot, max_frames=600)
