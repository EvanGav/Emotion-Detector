import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from EmotionDetector import EmotionDetector

# Initialize Flask app and enable CORS for the /analyze endpoint
app = Flask(__name__)
CORS(app, resources={r"/analyze": {"origins": "*"}})

# Enable debug mode and disable the reloader to prevent multiple instances of the server
app.config['DEBUG'] = True
app.config['USE_RELOADER'] = False

detector = EmotionDetector()

# Define routes
@app.route("/")
def index():
    return render_template("index.html")

# Define the /analyze endpoint to handle POST requests with JSON data containing a base64-encoded image
@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        # Get the JSON data from the request and check if it contains the "image_base64" key
        data = request.get_json(silent=True)
        if not data or "image_base64" not in data:
            return jsonify({"success": False, "error": "No image received"}), 400

        # Analyze the image using the EmotionDetector and return the result as JSON
        result = detector.analyze(data["image_base64"])
        return jsonify(result)

    except Exception as e:
        import traceback
        print("Global server error:", traceback.format_exc())
        return jsonify({"success": False, "error": f"Global server error: {str(e)}"}), 500

if __name__ == "__main__":
    print("Server started at http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)