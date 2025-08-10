#!/usr/bin/env python3
"""
Emotion Spotify Player - Complete Setup and Run Script (Fixed)
This script sets up everything needed and runs the emotion-based Spotify player
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = {
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        'spotipy': 'spotipy',
        'tensorflow': 'tensorflow',
        'pygame': 'pygame',
        'pandas': 'pandas',
        'requests': 'requests'
    }
    
    missing_packages = []
    
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package_name)
    
    return missing_packages

def install_missing_packages(packages):
    """Install missing packages using requirements.txt"""
    if packages:
        print(f"📦 Installing missing packages...")
        try:
            # Use requirements.txt for installation
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install packages: {e}")
            print("💡 Trying individual package installation...")
            # Fallback to individual packages
            for package in packages:
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                except subprocess.CalledProcessError as e:
                    print(f"❌ Failed to install {package}: {e}")
            return False
    return False

def check_model_files():
    """Check if required model files exist"""
    model_files = [
        'emotion_model.hdf5',
    ]
    
    missing_files = []
    
    for file in model_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    return missing_files

def download_models():
    """Download required models"""
    print("🔄 Downloading pre-trained emotion detection model...")
    try:
        import requests
        
        # Download the emotion model
        url = "https://github.com/oarriaga/face_classification/raw/master/trained_models/emotion_models/fer2013_mini_XCEPTION.102-0.66.hdf5"
        filename = "emotion_model.hdf5"
        
        if not os.path.exists(filename):
            print(f"📥 Downloading {filename}...")
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"✅ {filename} downloaded successfully!")
        else:
            print(f"✅ {filename} already exists")
            
    except Exception as e:
        print(f"❌ Error downloading models: {e}")
        return False
    
    return True

def check_spotify_credentials():
    """Check if Spotify credentials are configured"""
    try:
        with open('auth.json', 'r') as f:
            auth_data = json.load(f)
        
        required_keys = ['my_id', 'secret_key']
        for key in required_keys:
            if key not in auth_data or not auth_data[key]:
                print(f"❌ Missing {key} in auth.json")
                return False
        
        # Check if credentials are placeholders
        if auth_data['my_id'] == 'your_spotify_client_id' or auth_data['secret_key'] == 'your_spotify_client_secret':
            print("❌ Please update auth.json with your actual Spotify credentials")
            return False
            
        return True
    except Exception as e:
        print(f"❌ Error reading auth.json: {e}")
        return False

def test_webcam():
    """Test if webcam is working"""
    print("📸 Testing webcam...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print("✅ Webcam is working!")
                return True
            else:
                print("❌ Could not read from webcam")
                return False
        else:
            print("❌ Could not open webcam")
            return False
    except Exception as e:
        print(f"❌ Webcam test failed: {e}")
        return False

def manual_installation_guide():
    """Provide manual installation instructions"""
    print("\n🔧 Manual Installation Guide:")
    print("1. Install packages manually:")
    print("   pip install -r requirements.txt")
    print("2. Download emotion model:")
    print("   python download_pretrained_model.py")
    print("3. Update auth.json with your Spotify credentials")
    print("4. Run the main application:")
    print("   python working_emotion_spotify.py")

def main():
    """Main setup and run function"""
    print("🎭 Emotion Spotify Player - Complete Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher required")
        return
    
    # Update pip first
    print("🔄 Updating pip...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    except:
        print("⚠️ Could not update pip, continuing...")
    
    # Check dependencies
    missing_deps = check_dependencies()
    if missing_deps:
        print(f"📦 Missing packages: {', '.join(missing_deps)}")
        if not install_missing_packages(missing_deps):
            print("❌ Failed to install some packages")
            manual_installation_guide()
            return
    
    # Check model files
    missing_models = check_model_files()
    if missing_models:
        print(f"📦 Missing models: {', '.join(missing_models)}")
        if not download_models():
            print("❌ Failed to download models")
            manual_installation_guide()
            return
    
    # Check Spotify credentials
    if not check_spotify_credentials():
        print("\n🔧 To get Spotify credentials:")
        print("1. Go to https://developer.spotify.com/dashboard")
        print("2. Create a new app")
        print("3. Copy Client ID and Client Secret")
        print("4. Update auth.json with your credentials")
        return
    
    # Test webcam
    if not test_webcam():
        print("\n🔧 Webcam troubleshooting:")
        print("1. Check if camera is connected")
        print("2. Close other apps using the camera")
        print("3. Allow camera permissions")
        return
    
    print("\n✅ All checks passed! Starting Emotion Spotify Player...")
    print("🎵 Make sure Spotify is open on your device")
    print("📸 Look at the camera to start emotion detection")
    print("🎮 Press 'q' to quit")
    print("-" * 50)
    
    # Import and run the main application
    try:
        from working_emotion_spotify import EmotionSpotifyPlayer
        player = EmotionSpotifyPlayer()
        player.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Spotify is open and you're logged in")
        print("2. Check your internet connection")
        print("3. Verify your Spotify credentials in auth.json")

if __name__ == "__main__":
    main()
