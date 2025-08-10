import cv2
import numpy as np
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import time
import json
import sys

# Load Spotify credentials
with open('auth.json', 'r') as f:
    auth_data = json.load(f)

SPOTIFY_CLIENT_ID = auth_data.get('my_id', '')
SPOTIFY_CLIENT_SECRET = auth_data.get('secret_key', '')
SPOTIFY_REDIRECT_URI = 'http://localhost:8888/callback'
SCOPE = 'user-read-playback-state user-modify-playback-state user-read-currently-playing'

# Emotion categories
EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']

# Map emotions to Spotify search terms
EMOTION_PLAYLISTS = {
    'happy': 'happy upbeat',
    'sad': 'sad emotional',
    'angry': 'angry rock',
    'fear': 'calming relaxing',
    'surprise': 'energetic party',
    'neutral': 'chill ambient',
    'disgust': 'dark moody'
}

# CUSTOM PLAYLIST LINKS - EDIT THESE TO USE YOUR OWN PLAYLISTS
# Replace these Spotify URLs with your preferred playlists for each emotion
CUSTOM_PLAYLIST_LINKS = {
    'happy': 'https://open.spotify.com/playlist/37i9dQZF1DXavbotEztbyB?si=e0e6dc038af84c33',  # Happy Hits!
    'sad': 'https://open.spotify.com/playlist/37i9dQZF1DXavbotEztbyB?si=201b29c92e8241f9',    # Sad Songs
    'angry': 'https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd',  # Rock Classics
    'fear': 'https://open.spotify.com/playlist/37i9dQZF1DWXGfmQ0bRqYs',   # Peaceful Piano
    'surprise': 'https://open.spotify.com/playlist/37i9dQZF1DX6GwdWRQMQpq', # Dance Party
    'neutral': 'https://open.spotify.com/playlist/37i9dQZF1DXavbotEztbyB?si=e0e6dc038af84c33',   # Chill Hits
    'disgust': 'https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd'   # Dark & Stormy
}

class EnhancedEmotionSpotifyPlayer:
    def __init__(self):
        print("🎵 Initializing Enhanced Emotion Spotify Player...")
        
        # Initialize Spotify
        try:
            self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=SCOPE,
                cache_path='.cache'
            ))
            print("✅ Spotify connected successfully!")
        except Exception as e:
            print(f"❌ Spotify connection failed: {e}")
            sys.exit(1)
        
        # Initialize face detector
        self.face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # State variables
        self.current_emotion = 'neutral'
        self.current_playlist = None
        self.is_playing = False
        self.last_emotion_change = time.time()
        self.emotion_history = []
        
    def detect_emotion_enhanced(self, frame):
        """Enhanced emotion detection with better accuracy"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return None
            
        # Take the largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        
        # Extract face region
        face_roi = gray[y:y+h, x:x+w]
        face_resized = cv2.resize(face_roi, (100, 100))
        
        # Calculate facial features
        mouth_region = face_resized[60:90, 25:75]
        eye_region = face_resized[25:50, 25:75]
        
        # Calculate brightness and activity
        mouth_brightness = np.mean(mouth_region)
        eye_brightness = np.mean(eye_region)
        
        # Enhanced emotion detection
        if mouth_brightness > 120 and eye_brightness > 100:
            return 'happy'
        elif mouth_brightness < 80 and eye_brightness < 90:
            return 'sad'
        elif mouth_brightness > 110 and eye_brightness < 85:
            return 'angry'
        elif mouth_brightness > 130 and eye_brightness > 120:
            return 'surprise'
        else:
            return 'neutral'
    
    def get_emotion_feedback(self, emotion):
        """Provide detailed feedback about detected emotion"""
        feedback = {
            'happy': "😊 You're feeling happy and upbeat! Perfect for energetic music.",
            'sad': "😢 You're feeling a bit down. Let's find some comforting music.",
            'angry': "😠 You're feeling angry. Time for some powerful rock music!",
            'surprise': "😮 You're surprised! Let's match that energy with exciting music.",
            'neutral': "😐 You're feeling neutral. Perfect for some chill vibes.",
            'fear': "😨 You're feeling anxious. Let's calm things down.",
            'disgust': "🤢 You're feeling disgusted. Dark music might help express this."
        }
        return feedback.get(emotion, "🤔 Emotion detected but unclear.")
    
    def search_spotify_playlist(self, emotion):
        """Search Spotify for playlist matching emotion"""
        search_term = EMOTION_PLAYLISTS.get(emotion, 'mood')
        print(f"🔍 Searching Spotify for: {search_term}")
        
        try:
            results = self.sp.search(q=search_term, type='playlist', limit=3)
            playlists = results['playlists']['items']
            
            if playlists:
                best_playlist = max(playlists, key=lambda x: x['followers']['total'])
                return best_playlist['uri']
        except Exception as e:
            print(f"❌ Spotify search error: {e}")
        
        return None
    
    def start_playback(self, playlist_uri):
        """Start playing the selected playlist"""
        try:
            devices = self.sp.devices()
            if not devices['devices']:
                print("❌ No active Spotify devices found!")
                print("💡 Please open Spotify on your computer and try again")
                return False
            
            device_id = devices['devices'][0]['id']
            self.sp.start_playback(device_id=device_id, context_uri=playlist_uri)
            self.is_playing = True
            print("✅ Playback started!")
            return True
            
        except Exception as e:
            print(f"❌ Playback error: {e}")
            return False
    
    def run_5_second_cycle(self):
        """Main application loop with 5-second emotion detection cycle"""
        print("🚀 Starting Enhanced Emotion Spotify Player with 5-second cycles...")
        print("📸 Make sure your webcam is connected!")
        print("🎵 Make sure Spotify is open on your device!")
        print("\n📋 TO EDIT PLAYLIST LINKS:")
        print("   Open this file (final_enhanced_emotion_player.py)")
        print("   Find the CUSTOM_PLAYLIST_LINKS dictionary")
        print("   Replace the Spotify URLs with your preferred playlists")
        print("Press 'q' to quit")
        print("-" * 50)
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Could not open webcam!")
            return
            
        print("✅ Webcam opened successfully!")
        
        start_time = time.time()
        last_emotion_time = start_time
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read from webcam")
                break
            
            # Handle keyboard
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("👋 Quitting...")
                break
            
            current_time = time.time()
            elapsed = current_time - last_emotion_time
            
            # 5-second emotion detection cycle
            if elapsed >= 5.0:
                detected_emotion = self.detect_emotion_enhanced(frame)
                
                if detected_emotion:
                    if detected_emotion != self.current_emotion:
                        print(f"\n🎭 EMOTION DETECTED: {detected_emotion.upper()}")
                        print(f"   {self.get_emotion_feedback(detected_emotion)}")
                        
                        self.current_emotion = detected_emotion
                        
                        # Find and play new playlist
                        playlist_uri = self.search_spotify_playlist(detected_emotion)
                        if playlist_uri:
                            if self.start_playback(playlist_uri):
                                self.current_playlist = playlist_uri
                    else:
                        print(f"✅ Emotion confirmed: {detected_emotion}")
                
                last_emotion_time = current_time
            
            # Display info on frame
            cv2.putText(frame, f"Emotion: {self.current_emotion}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Next check: {max(0, 5 - int(elapsed))}s", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            # Show emotion feedback
            feedback = self.get_emotion_feedback(self.current_emotion)
            cv2.putText(frame, feedback[:50], (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Show webcam
            cv2.imshow('Emotion Spotify Player - 5s Detection Cycle', frame)
        
        cap.release()
        cv2.destroyAllWindows()
        print("👋 Goodbye!")

if __name__ == "__main__":
    try:
        player = EnhancedEmotionSpotifyPlayer()
        player.run_5_second_cycle()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure your webcam is working")
        print("2. Make sure Spotify is open and you're logged in")
        print("3. Check your internet connection")
        print("4. Edit CUSTOM_PLAYLIST_LINKS in the code to use your preferred playlists")
