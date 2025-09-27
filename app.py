import os
import subprocess
import tempfile
from flask import Flask, request, jsonify, send_file
from flask import send_from_directory


app = Flask(__name__)

BASE_CLONE_DIR = os.path.join(tempfile.gettempdir(), "cloned_repos")
BASE_REPORT_DIR = os.path.join(tempfile.gettempdir(), "gitstats_reports")

os.makedirs(BASE_CLONE_DIR, exist_ok=True)
os.makedirs(BASE_REPORT_DIR, exist_ok=True)

def get_repos(user):
    # Use GitHub API to get public repos for a user
    import requests
    url = f"https://api.github.com/users/{user}/repos"
    resp = requests.get(url)
    repos = [{"name": r["name"], "clone_url": r["clone_url"]} for r in resp.json()]
    return repos

def clone_repo(clone_url, repo_name):
    repo_dir = os.path.join(BASE_CLONE_DIR, repo_name)
    if os.path.exists(repo_dir):
        return repo_dir
    subprocess.check_call(["git", "clone", clone_url, repo_dir])
    return repo_dir

def run_gitstats(repo_dir, report_dir):
    # Assumes gitstats is installed and available in PATH
    subprocess.check_call(["gitstats", repo_dir, report_dir])

@app.route("/repos/<username>", methods=["GET"])
def repos(username):
    repos = get_repos(username)
    return jsonify(repos)

@app.route("/clone", methods=["POST"])
def clone():
    data = request.json
    clone_url = data.get("clone_url")
    repo_name = data.get("repo_name")
    if not clone_url or not repo_name:
        return jsonify({"error": "clone_url and repo_name required"}), 400
    try:
        repo_dir = clone_repo(clone_url, repo_name)
        return jsonify({"repo_dir": repo_dir})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/gitstats", methods=["POST"])
def gitstats_report():
    data = request.json
    repo_name = data.get("repo_name")
    if not repo_name:
        return jsonify({"error": "repo_name required"}), 400
    repo_dir = os.path.join(BASE_CLONE_DIR, repo_name)
    report_dir = os.path.join(BASE_REPORT_DIR, repo_name)
    try:
        run_gitstats(repo_dir, report_dir)
        return jsonify({"report_url": f"/report/{repo_name}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/report/<repo_name>/<path:filename>", methods=["GET"])
def get_report_file(repo_name, filename):
    report_dir = os.path.join(BASE_REPORT_DIR, repo_name)
#    if not filename.endswith('.html'):
#        return jsonify({"error": "Only .html files are allowed"}), 400
    file_path = os.path.join(report_dir, filename)
    if not os.path.exists(file_path):
        return jsonify({"error": "Report file not found"}), 404
    return send_from_directory(report_dir, filename)

if __name__ == "__main__":
    #app.run(debug=True)
    app.run(debug=True, host='0.0.0.0', port=8080)
