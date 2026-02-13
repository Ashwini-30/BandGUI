"""
Download gesture videos from Google Drive
Downloads all videos (A-Z, 0-9, Thumbs_Up, Thumbs_Down) from shared folder
"""

import os
import gdown

# Google Drive folder ID from the URL
# https://drive.google.com/drive/folders/1sSvCaZ-gr5B8gqFLzG5us2g4kBKaNXtL?usp=drive_link
FOLDER_ID = "1sSvCaZ-gr5B8gqFLzG5us2g4kBKaNXtL"

# Output directory
OUTPUT_DIR = "assets/videos"

def download_google_drive_folder():
    """Download all videos from Google Drive folder"""
    
    # Create output directory if it doesn't exist
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Download the entire folder
    folder_url = f"https://drive.google.com/drive/folders/{FOLDER_ID}"
    
    print(f"Downloading videos from Google Drive...")
    print(f"Folder URL: {folder_url}")
    print(f"Output directory: {OUTPUT_DIR}")
    
    try:
        # Use gdown to download the folder
        gdown.download_folder(
            url=folder_url,
            output=OUTPUT_DIR,
            quiet=False,
            use_cookies=False
        )
        print("\n✓ Videos downloaded successfully!")
        
        # List downloaded files
        print("\nDownloaded files:")
        for file in os.listdir(OUTPUT_DIR):
            if not file.startswith('.'):
                print(f"  - {file}")
                
    except Exception as e:
        print(f"\n✗ Error downloading videos: {e}")
        print("\nAlternative method:")
        print("1. Open the Google Drive folder in your browser")
        print("2. Select all videos")
        print("3. Right-click and download")
        print(f"4. Extract the zip file to: {os.path.abspath(OUTPUT_DIR)}")

if __name__ == "__main__":
    download_google_drive_folder()
