"""Flask REST API and web dashboard for LogGuard."""
from pathlib import Path
from flask import Flask, jsonify, request, render_template
from log_analyzer import analyze_file

app = Flask(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent

def resolve_log_path(user_path: str) -> Path:
    """Resolve a requested path and prevent access outside the project folder."""
    candidate = (PROJECT_ROOT / user_path).resolve()
    if candidate != PROJECT_ROOT and PROJECT_ROOT not in candidate.parents:
        raise ValueError("Only files inside the project directory can be read.")
    if not candidate.is_file():
        raise FileNotFoundError("Log file not found.")
    return candidate

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "LogGuard"})

@app.get("/summary")
def summary():
    requested = request.args.get("file", "sample_logs/app.log")
    try:
        result = analyze_file(resolve_log_path(requested))
        return jsonify(result)
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

@app.get("/errors")
def errors():
    requested = request.args.get("file", "sample_logs/app.log")
    try:
        result = analyze_file(resolve_log_path(requested))
        limit = request.args.get("limit", default=10, type=int)
        if limit is None or limit < 1 or limit > 100:
            return jsonify({"error": "limit must be between 1 and 100"}), 400
        return jsonify({
            "file": result["file"],
            "error_count": result["error_count"],
            "errors": result["latest_errors"][-limit:],
        })
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
