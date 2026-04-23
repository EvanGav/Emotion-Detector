import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import cv2
import numpy as np
import base64
from deepface import DeepFace

class EmotionDetector:
    """
    EmotionDetector class that uses DeepFace to analyze emotions from a base64-encoded image.
    The analyze method decodes the image, processes it with DeepFace, and returns the dominant emotion, its score, and all emotion scores in a clean format.
    """
    def __init__(self):
        print("EmotionDetector initialized avec DeepFace")

    def analyze(self, base64_image: str) -> dict:
        """
        Analyze a base64-encoded image to detect emotions using DeepFace.
        Args:
            base64_image (str): A base64-encoded string representing the image to analyze.
        Returns:
            dict: A dictionary containing the success status, dominant emotion, its score, and all emotion scores.
        """
        try:
            # Nettoyage du base64
            if "," in base64_image:
                base64_image = base64_image.split(",", 1)[1]

            # Decode the base64 image and convert it to a format suitable for OpenCV
            img_bytes = base64.b64decode(base64_image)
            nparr = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if img is None:
                raise ValueError("Impossible de décoder l'image")

            # Analyze the image with DeepFace to detect emotions
            results = DeepFace.analyze(
                img,
                actions=["emotion"],
                enforce_detection=False,
                detector_backend="opencv",   # stable et rapide
                silent=True,
                align=True
            )

            # DeepFace can return a list of results if multiple faces are detected, or a single result if only one face is detected. We will handle both cases.
            if isinstance(results, list):
                result = results[0]
            else:
                result = results

            # Extract emotions and find the dominant emotion and its score
            emotions = result["emotion"]

            emotions_clean = {k: float(v) for k, v in emotions.items()}
            # Find the dominant emotion and its score
            dominant_emotion = max(emotions_clean, key=emotions_clean.get)
            dominant_score = round(emotions_clean[dominant_emotion], 2)

            # Return the results in a clean format
            return {
                "success": True,
                "dominant_emotion": dominant_emotion,
                "dominant_score": dominant_score,
                "all_emotions": {k: round(v, 2) for k, v in emotions_clean.items()}
            }

        except Exception as e:
            import traceback
            print("Erreur dans EmotionDetector.analyze :", traceback.format_exc())
            return {
                "success": False,
                "error": str(e)
            }