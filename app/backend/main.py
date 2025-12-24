from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
import sys
import joblib
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
from pipeline.features import FeatureExtractor
from ultralytics import YOLO
import cv2

app = FastAPI(title="GMA Analysis API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Model
MODEL_PATH = os.path.join(os.path.dirname(__file__), '../../data/models/gma_rf_v2.pkl')
try:
    clf = joblib.load(MODEL_PATH)
    print(f"Loaded model from {MODEL_PATH}")
except Exception as e:
    print(f"Error loading model: {e}")
    clf = None

# Load Pose Model
pose_model = YOLO('yolov8n-pose.pt')

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": clf is not None}

@app.post("/analyze")
async def analyze_video(file: UploadFile = File(...)):
    if not clf:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    # Save temp file
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # Process Video
        cap = cv2.VideoCapture(temp_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0: fps = 30
        
        keypoints_history = []
        frame_count = 0
        max_frames = 600 # Limit for MVP speed
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret or frame_count >= max_frames:
                break
            
            frame_count += 1
            results = pose_model(frame, verbose=False)
            
            if results[0].keypoints is not None and results[0].keypoints.xy.numel() > 0:
                kps = results[0].keypoints.xy[0].cpu().numpy()
                keypoints_history.append(kps)
            else:
                keypoints_history.append(np.zeros((17, 2)))
                
        cap.release()
        
        if not keypoints_history:
            raise HTTPException(status_code=400, detail="No pose detected in video")
            
        # Extract Features
        extractor = FeatureExtractor(fps=fps)
        df_features = extractor.extract_features(keypoints_history)
        
        # Aggregate for Model
        avg_symmetry_diff = (df_features['arm_symmetry_diff'].mean() + df_features['leg_symmetry_diff'].mean()) / 2
        jerk_cols = [c for c in df_features.columns if 'jerk' in c]
        avg_jerk = df_features[jerk_cols].mean().mean()
        
        video_features = pd.DataFrame([{
            'mean_qom': df_features['total_qom'].mean(),
            'std_qom': df_features['total_qom'].std(),
            'mean_jerk': avg_jerk,
            'mean_symmetry': avg_symmetry_diff
        }])
        
        # Predict
        prediction = clf.predict(video_features)[0]
        probability = clf.predict_proba(video_features)[0][1]
        
        result = {
            "filename": file.filename,
            "risk_score": float(probability),
            "classification": "RISK" if prediction == 1 else "NORMAL",
            "metrics": {
                "quantity_of_motion": float(video_features['mean_qom'][0]),
                "variability": float(video_features['std_qom'][0]),
                "smoothness_jerk": float(video_features['mean_jerk'][0]),
                "asymmetry": float(video_features['mean_symmetry'][0])
            },
            "frames_processed": frame_count
        }
        
        return result
        
    except Exception as e:
        print(f"Error processing video: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
