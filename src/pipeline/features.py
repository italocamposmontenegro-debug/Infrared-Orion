import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

class FeatureExtractor:
    def __init__(self, fps=30):
        self.fps = fps
        # Keypoint indices for YOLOv8-pose (COCO format)
        # 0: Nose, 1: L-Eye, 2: R-Eye, 3: L-Ear, 4: R-Ear
        # 5: L-Shoulder, 6: R-Shoulder, 7: L-Elbow, 8: R-Elbow, 9: L-Wrist, 10: R-Wrist
        # 11: L-Hip, 12: R-Hip, 13: L-Knee, 14: R-Knee, 15: L-Ankle, 16: R-Ankle
        self.keypoints_map = {
            'nose': 0,
            'left_shoulder': 5, 'right_shoulder': 6,
            'left_elbow': 7, 'right_elbow': 8,
            'left_wrist': 9, 'right_wrist': 10,
            'left_hip': 11, 'right_hip': 12,
            'left_knee': 13, 'right_knee': 14,
            'left_ankle': 15, 'right_ankle': 16
        }
        
    def smooth_signal(self, data, window_length=5, polyorder=2):
        """
        Apply Savitzky-Golay filter to smooth the signal.
        data: shape (n_frames, n_keypoints, 2)
        """
        # We need at least window_length frames
        if len(data) < window_length:
            return data
            
        # Apply filter along the time axis (axis 0)
        smoothed = savgol_filter(data, window_length, polyorder, axis=0)
        return smoothed

    def normalize_pose(self, keypoints):
        """
        Normalize keypoints relative to trunk length (shoulder midpoint to hip midpoint).
        keypoints: shape (n_frames, 17, 2)
        """
        normalized_kps = np.zeros_like(keypoints)
        
        for i in range(len(keypoints)):
            frame_kps = keypoints[i]
            
            # Calculate trunk center and length
            l_shoulder = frame_kps[self.keypoints_map['left_shoulder']]
            r_shoulder = frame_kps[self.keypoints_map['right_shoulder']]
            l_hip = frame_kps[self.keypoints_map['left_hip']]
            r_hip = frame_kps[self.keypoints_map['right_hip']]
            
            shoulder_mid = (l_shoulder + r_shoulder) / 2
            hip_mid = (l_hip + r_hip) / 2
            
            trunk_center = (shoulder_mid + hip_mid) / 2
            trunk_length = np.linalg.norm(shoulder_mid - hip_mid)
            
            if trunk_length == 0:
                trunk_length = 1.0 # Prevent division by zero
                
            # Center and scale
            normalized_kps[i] = (frame_kps - trunk_center) / trunk_length
            
        return normalized_kps

    def calculate_derivatives(self, keypoints):
        """
        Calculate velocity and acceleration.
        keypoints: shape (n_frames, n_kps, 2)
        """
        # Velocity: diff between frames * fps
        velocity = np.diff(keypoints, axis=0) * self.fps
        # Pad with zero at the beginning to maintain shape
        velocity = np.vstack([np.zeros((1, keypoints.shape[1], 2)), velocity])
        
        # Acceleration
        acceleration = np.diff(velocity, axis=0) * self.fps
        acceleration = np.vstack([np.zeros((1, keypoints.shape[1], 2)), acceleration])
        
        # Jerk (3rd derivative)
        jerk = np.diff(acceleration, axis=0) * self.fps
        jerk = np.vstack([np.zeros((1, keypoints.shape[1], 2)), jerk])
        
        return velocity, acceleration, jerk

    def extract_features(self, raw_keypoints_history):
        """
        Main method to process a sequence of keypoints and return a DataFrame of metrics.
        raw_keypoints_history: list or array of shape (n_frames, 17, 2)
        """
        data = np.array(raw_keypoints_history)
        
        # 1. Preprocessing: Smoothing
        smoothed_data = self.smooth_signal(data, window_length=7, polyorder=2)
        
        # 2. Normalization
        norm_data = self.normalize_pose(smoothed_data)
        
        # 3. Derivatives
        vel, acc, jerk = self.calculate_derivatives(norm_data)
        
        # 4. Compute Metrics per frame
        metrics = []
        
        limbs = ['left_wrist', 'right_wrist', 'left_ankle', 'right_ankle']
        
        for i in range(len(data)):
            frame_metrics = {'frame': i}
            
            # Quantity of Motion (QoM): Magnitude of velocity for limbs
            total_qom = 0
            for limb in limbs:
                idx = self.keypoints_map[limb]
                v_mag = np.linalg.norm(vel[i, idx])
                a_mag = np.linalg.norm(acc[i, idx])
                j_mag = np.linalg.norm(jerk[i, idx])
                
                frame_metrics[f'{limb}_vel'] = v_mag
                frame_metrics[f'{limb}_acc'] = a_mag
                frame_metrics[f'{limb}_jerk'] = j_mag
                total_qom += v_mag
                
            frame_metrics['total_qom'] = total_qom
            
            # Symmetry: Correlation isn't per-frame, but we can compute instantaneous difference
            l_arm_vel = np.linalg.norm(vel[i, self.keypoints_map['left_wrist']])
            r_arm_vel = np.linalg.norm(vel[i, self.keypoints_map['right_wrist']])
            frame_metrics['arm_symmetry_diff'] = abs(l_arm_vel - r_arm_vel)
            
            l_leg_vel = np.linalg.norm(vel[i, self.keypoints_map['left_ankle']])
            r_leg_vel = np.linalg.norm(vel[i, self.keypoints_map['right_ankle']])
            frame_metrics['leg_symmetry_diff'] = abs(l_leg_vel - r_leg_vel)
            
            metrics.append(frame_metrics)
            
        return pd.DataFrame(metrics)
