
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "Hello! Jenkins CI/CD Pipeline is working."

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": "python-flask-app"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
