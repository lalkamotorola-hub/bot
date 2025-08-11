# web_app.py
from flask import Flask, render_template, jsonify
from database import get_history
import threading

app = Flask(__name__, template_folder="templates")

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/chat/<int:user_id>')
def chat(user_id):
    history = get_history(user_id, limit=50)
    return jsonify(history)

def run_web():
    app.run(host="127.0.0.1", port=5000, debug=False)

if __name__ == '__main__':
    threading.Thread(target=run_web, daemon=True).start()
    print("🌐 Web UI: http://127.0.0.1:5000")