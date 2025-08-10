# Emotion-Based Spotify Player 🎵😊

An intelligent music player that detects your facial emotions in real-time and automatically plays Spotify playlists matching your mood.

## Features ✨

- **Real-time Emotion Detection**: Uses computer vision to analyze facial expressions
- **Smart Playlist Selection**: Automatically chooses Spotify playlists based on detected emotions
- **5-Second Detection Cycle**: Continuously monitors emotions with configurable timing
- **Visual Feedback**: Live webcam feed with emotion overlay
- **Customizable Playlists**: Easy-to-edit playlist mappings for each emotion
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Supported Emotions 🎭

- **Happy** 😊 - Upbeat, energetic music
- **Sad** 😢 - Emotional, comforting tracks
- **Angry** 😠 - Powerful rock music
- **Fear** 😨 - Calming, relaxing tunes
- **Surprise** 😮 - Exciting party music
- **Neutral** 😐 - Chill ambient vibes
- **Disgust** 🤢 - Dark, moody selections

## Installation 🚀

### Prerequisites
- Python 3.7+
- Spotify Premium account
- Webcam
- Spotify app installed and logged in

### 1. Clone the Repository
```bash
git clone [repository-url]
cd emotion-spotify-player
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Spotify API
1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Add `http://localhost:8888/callback` as a redirect URI
4. Copy your Client ID and Client Secret

### 4. Configure Authentication
Create `auth.json` in the project root:
```json
{
    "my_id": "your-spotify-client-id",
    "secret_key": "your-spotify-client-secret"
}
```

## Usage 🎯

### Quick Start
```bash
python final_enhanced_emotion_player.py
```

### What Happens
1. Application initializes and connects to Spotify
2. Webcam opens for emotion detection
3. Every 5 seconds, your face is analyzed
4. Music automatically plays based on your detected emotion
5. Press 'q' to quit

### Customizing Playlists 🎼
Edit the `CUSTOM_PLAYLIST_LINKS` dictionary in `final_enhanced_emotion_player.py`:

```python
CUSTOM_PLAYLIST_LINKS = {
    'happy': 'your-custom-happy-playlist-url',
    'sad': 'your-custom-sad-playlist-url',
    # ... continue for other emotions
}
```

## File Structure 📁

```
emotion-spotify-player/
├── final_enhanced_emotion_player.py  # Main application
├── setup_and_run_fixed.py           # Setup script
├── requirements.txt                  # Python dependencies
├── auth.json                       # Spotify credentials (create this)
├── download_pretrained_model.py     # Model downloader
├── README.md                       # This file
└── data/                          # Additional data files
```

## Troubleshooting 🔧

### Common Issues

**"No active Spotify devices found"**
- Ensure Spotify app is open and logged in
- Check internet connection

**"Could not open webcam"**
- Verify webcam is connected and not in use by another application
- Check camera permissions in system settings

**"Spotify connection failed"**
- Verify credentials in `auth.json`
- Check Spotify app permissions

**"Failed to read from webcam"**
- Try a different camera index (edit cv2.VideoCapture(0) to cv2.VideoCapture(1))
- Update camera drivers

### Error Messages
- **❌**: Indicates a failure that needs attention
- **✅**: Indicates successful operation
- **📸**: Webcam-related messages
- **🎵**: Spotify/music-related messages

## Technical Details 🔬

### Emotion Detection Algorithm
- Uses Haar cascades for face detection
- Analyzes brightness patterns in facial regions
- Enhanced accuracy through region-specific analysis (eyes, mouth)
- 5-second cycle prevents rapid mood switching

### Spotify Integration
- Uses Spotipy library for Spotify Web API
- OAuth2 authentication flow
- Device discovery and playback control
- Playlist search and URI extraction

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License 📄

This project is open source. Feel free to use, modify, and distribute according to your needs.

## Support 💬

For issues or questions:
- Check the troubleshooting section above
- Review error messages in the console
- Ensure all prerequisites are met
- Verify Spotify API credentials

---

**Enjoy your personalized emotion-based music experience!** 🎶
