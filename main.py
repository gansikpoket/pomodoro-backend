from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta


app = Flask(__name__)
CORS(app)
subjects = []
sessions = []

@app.route("/subjects")
def get_subjects():
    return jsonify(subjects)

@app.route("/subjects", methods=["POST"])
def create_subject():
    data = request.get_json()
    subjects.append({"id": len(subjects) + 1, "name": data["name"]})
    return jsonify(subjects[-1])

@app.route("/subjects/<int:subject_id>", methods=["DELETE"])
def delete_subject(subject_id):
    global subjects
    subjects = [s for s in subjects if s["id"] != subject_id]
    return jsonify({"success": True})


@app.route("/sessions")
def get_sessions():
    return jsonify(sessions)

@app.route("/sessions", methods=["POST"])
def create_sessions():
    data = request.get_json()
    subject_name = next((s["name"] for s in subjects if s["id"] == int(data["subject_id"])), "")
    sessions.append({"id": len(sessions) + 1, 
                     "subject_id": data["subject_id"],
                     "subject_name": subject_name,
                     "duration": data["duration"], 
                     "created_at":datetime.now().isoformat()})
    return jsonify(sessions[-1])

@app.route("/sessions/<int:sessions_id>", methods=["DELETE"])
def delete_sessions(sessions_id):
    global sessions
    sessions = [s for s in sessions if s["id"] != sessions_id]
    return jsonify({"success": True})


@app.route("/stats")
def get_stats():
    total_minutes = sum(s["duration"] for s in sessions)
    total_hours = total_minutes / 60
    now = datetime.now()
    week_ago = now - timedelta(days=7)
    sessions_this_week = [s for s in sessions if datetime.fromisoformat(s["created_at"]) > week_ago]
    by_subject = []
    for subject in subjects:
        minutes = sum(s["duration"] for s in sessions if s["subject_id"] == subject["id"])
        by_subject.append({"name": subject["name"], "minutes": minutes})
    by_weekday = {"Mon": 0, "Tue": 0, "Wed": 0, "Thu": 0, "Fri": 0, "Sat": 0, "Sun": 0}
    for s in sessions:
        day = datetime.fromisoformat(s["created_at"]).strftime("%a")
        by_weekday[day] += s["duration"]
    return jsonify({
        "streak": 0,
        "total_hours": total_hours,
        "sessions_this_week": len(sessions_this_week),
        "by_subject": by_subject,
        "by_weekday": by_weekday})
    




if __name__ == "__main__":
    app.run(debug=True)


