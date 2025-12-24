import os
import subprocess

def download_video(query, output_filename, label_dir):
    """
    Searches YouTube for 'query' and downloads the first result to 'label_dir/output_filename'.
    """
    output_path = os.path.join(label_dir, output_filename)
    if os.path.exists(output_path):
        print(f"File {output_path} already exists. Skipping.")
        return

    print(f"Downloading '{query}' to {output_path}...")
    
    # yt-dlp search command: "ytsearch1:<query>" downloads the first result
    cmd = [
        "yt-dlp",
        f"ytsearch1:{query}",
        "-o", output_path,
        "--format", "mp4[height<=720]", # Limit quality for speed
        "--force-overwrites"
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("Download successful.")
    except subprocess.CalledProcessError as e:
        print(f"Error downloading {query}: {e}")

def main():
    base_dir = "data/raw/real"
    normal_dir = os.path.join(base_dir, "normal")
    risk_dir = os.path.join(base_dir, "risk")
    
    os.makedirs(normal_dir, exist_ok=True)
    os.makedirs(risk_dir, exist_ok=True)
    
    # Dictionary of {filename: search_query}
    # NORMAL
    normal_videos = {
        "normal_writhing.mp4": "Prechtl Normal Writhing Movements",
        "normal_fidgety.mp4": "Prechtl Normal Fidgety Movements 3 months",
        "normal_example_trust.mp4": "General Movements Assessment Example GM Trust"
    }
    
    # RISK (Abnormal)
    risk_videos = {
        "cramped_synchronized.mp4": "Cramped Synchronized General Movements",
        "absent_fidgety.mp4": "Abnormal Fidgety Movements Absent",
        "poor_repertoire.mp4": "Poor Repertoire General Movements"
    }
    
    print("--- Downloading NORMAL samples ---")
    for fname, query in normal_videos.items():
        download_video(query, fname, normal_dir)
        
    print("\n--- Downloading RISK samples ---")
    for fname, query in risk_videos.items():
        download_video(query, fname, risk_dir)

if __name__ == "__main__":
    main()
