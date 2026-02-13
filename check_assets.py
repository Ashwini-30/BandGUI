#!/usr/bin/env python3
"""
Check which gesture assets (images and videos) are present or missing
"""

import os
import config

def check_assets():
    """Check which images and videos are present for all gestures"""
    
    print("=" * 70)
    print("GESTURE ASSET STATUS CHECK")
    print("=" * 70)
    
    missing_videos = []
    missing_images = []
    present_videos = []
    present_images = []
    
    for gesture in config.ALL_GESTURES:
        # Check video
        video_found = False
        for ext in ['.mp4', '.MP4', '.mov', '.MOV', '.avi', '.AVI']:
            video_path = os.path.join(config.VIDEOS_DIR, f"{gesture}{ext}")
            if os.path.exists(video_path):
                video_found = True
                present_videos.append(gesture)
                break
        
        if not video_found:
            missing_videos.append(gesture)
        
        # Check image
        image_found = False
        for ext in ['.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG']:
            image_path = os.path.join(config.IMAGES_DIR, f"{gesture}{ext}")
            if os.path.exists(image_path):
                image_found = True
                present_images.append(gesture)
                break
        
        if not image_found:
            missing_images.append(gesture)
    
    # Print results
    print(f"\n📊 SUMMARY:")
    print(f"  Total gestures: {len(config.ALL_GESTURES)}")
    print(f"  Videos present: {len(present_videos)}")
    print(f"  Videos missing: {len(missing_videos)}")
    print(f"  Images present: {len(present_images)}")
    print(f"  Images missing: {len(missing_images)}")
    
    if missing_videos:
        print(f"\n❌ MISSING VIDEOS ({len(missing_videos)}):")
        for gesture in missing_videos:
            print(f"  - {gesture}")
    else:
        print("\n✓ All videos present!")
    
    if missing_images:
        print(f"\n⚠️  MISSING IMAGES ({len(missing_images)}):")
        print("  (App will show 🖐️ emoji placeholder for these)")
        for gesture in missing_images:
            print(f"  - {gesture}")
    else:
        print("\n✓ All images present!")
    
    print("\n" + "=" * 70)
    
    # Return lists for further processing if needed
    return {
        'missing_videos': missing_videos,
        'missing_images': missing_images,
        'present_videos': present_videos,
        'present_images': present_images
    }

if __name__ == "__main__":
    check_assets()
