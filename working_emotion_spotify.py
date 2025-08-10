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
EMOTIONS = ['neutral', 'happy', 'sad', 'angry', 'surprise']

# Map emotions to Spotify search terms
EMOTION_PLAYLISTS = {
    'happy': 'happy upbeat',
    'sad': 'sad emotional',
    'angry': 'angry rock',
    'surprise': 'energetic party',
    'neutral': 'chill ambient'
}

class EmotionSpotifyPlayer:
    def __init__(self):
        print("🎵 Initializing Emotion Spotify Player...")
        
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
        
    def detect_emotion_from_face(self, frame):
        """Detect emotion from facial expression using OpenCV"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return None
            
        # Take the largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        
        # Extract face region
        face_roi = gray[y:y+h, x:x+w]
        
        # Resize for consistent processing
        face_resized = cv2.resize(face_roi, (100, 100))
        
        # Simple emotion detection based on facial features
        emotion = self.analyze_facial_features(face_resized)
        
        return emotion
    
    def analyze_facial_features(self, face):
        """Analyze facial features to determine emotion"""
        # Calculate various facial metrics
        height, width = face.shape
        
        # Divide face into regions
        eye_region = face[20:40, 20:80]
        mouth_region = face[60:90, 25:75]
        
        # Calculate brightness/activity
        eye_brightness = np.mean(eye_region)
        mouth_brightness = np.mean(mouth_region)
        
        # Calculate edge density (indicating expression)
        eye_edges = cv2.Canny(eye_region, 50, 150)
        mouth_edges = cv2.Canny(mouth_region, 50, 150)
        
        eye_edge_density = np.sum(eye_edges) / eye_region.size
        mouth_edge_density = np.sum(mouth_edges) / mouth_region.size
        
        # Simple emotion classification based on features
        if mouth_brightness > 120 and eye_brightness > 100:
            return 'happy'
        elif mouth_brightness < 80 and eye_brightness < 90:
            return 'sad'
        elif mouth_edge_density > 0.3 and eye_edge_density > 0.2:
            return 'angry'
        elif mouth_brightness > 140 and eye_brightness > 120:
            return 'surprise'
        else:
            return 'neutral'
    
    def search_spotify_playlist(self, emotion):
        """Search Spotify for playlist matching emotion"""
        search_term = EMOTION_PLAYLISTS.get(emotion, 'mood')
        print(f"🔍 Searching Spotify for: {search_term}")
        
        try:
            results = self.sp.search(q=search_term, type='playlist', limit=5)
            playlists = results['playlists']['items']
            
            if playlists:
                # Return the most popular playlist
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
            
            # Use the first available device
            device_id = devices['devices'][0]['id']
            self.sp.start_playback(device_id=device_id, context_uri=playlist_uri)
            self.is_playing = True
            print("✅ Playback started!")
            return True
            
        except Exception as e:
            print(f"❌ Playback error: {e}")
            return False
    
    def get_current_track_info(self):
        """Get current playing track info"""
        try:
            current = self.sp.current_playback()
            if current and current['is_playing']:
                track = current['item']
                return {
                    'name': track['name'],
                    'artist': track['artists'][0]['name'],
                    'album': track['album']['name']
                }
        except:
            pass
        return None
    
    def run(self):
        """Main application loop"""
        print("🚀 Starting Emotion Spotify Player...")
        print("📸 Make sure your webcam is connected!")
        print("🎵 Make sure Spotify is open on your device!")
        print("Press 'q' to quit")
        print("-" * 50)
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Could not open webcam!")
            return
            
        emotion_check_interval = 3  # seconds
        last_check = time.time()
        
        print("✅ Webcam opened successfully!")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read from webcam")
                break
            
            # Handle keyboard
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("👋 Quitting...")
                break
            
            # Detect emotion periodically
            if time.time() - last_check > emotion_check_interval:
                detected_emotion = self.detect_emotion_from_face(frame)
                
                if detected_emotion and detected_emotion != self.current_emotion:
                    print(f"🎭 Emotion changed: {self.current_emotion} → {detected_emotion}")
                    self.current_emotion = detected_emotion
                    
                    # Find and play new playlist
                    playlist_uri = self.search_spotify_playlist(detected_emotion)
                    if playlist_uri:
                        if self.start_playback(playlist_uri):
                            self.current_playlist = playlist_uri
                
                last_check = time.time()
            
            # Display info on frame
            cv2.putText(frame, f"Emotion: {self.current_emotion}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Draw rectangle around detected face
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_detector.detectMultiScale(gray, 1.3, 5)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            track_info = self.get_current_track_info()
            if track_info:
                cv2.putText(frame, f"Playing: {track_info['name']}", (10, 70), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f"Artist: {track_info['artist']}", (10, 100), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show webcam
            cv2.imshow('Emotion Spotify Player - Press q to quit', frame)
        
        cap.release()
        cv2.destroyAllWindows()
        print("👋 Goodbye!")

if __name__ == "__main__":
    try:
        player = EmotionSpotifyPlayer()
        player.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure your webcam is working")
        print("2. Make sure Spotify is open and you're logged in")
        print("3. Check your internet connection")
