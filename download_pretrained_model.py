import requests

def download_emotion_model():
    url = "https://github.com/oarriaga/face_classification/raw/master/trained_models/emotion_models/fer2013_mini_XCEPTION.102-0.66.hdf5"
    filename = "emotion_model.hdf5"
    print(f"Downloading pre-trained emotion detection model from {url} ...")
    response = requests.get(url)
    if response.status_code == 200:
        with open(filename, "wb") as f:
            f.write(response.content)
        print(f"Model downloaded and saved as {filename}")
    else:
        print("Failed to download the model. Please check the URL or your internet connection.")

if __name__ == "__main__":
    download_emotion_model()
