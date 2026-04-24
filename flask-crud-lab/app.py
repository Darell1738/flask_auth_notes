from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory database
events = []
next_id = 1

def find_event(event_id):
    """Return the event with the given id, or None if not found."""
    for event in events:
        if event["id"] == event_id:
            return event
    return None

# Welcome message
@app.route("/", methods=["GET"])
def welcome():
    return jsonify({"message": "Welcome to the Events API"}), 200

# GET all events
@app.route("/events", methods=["GET"])
def get_events():
    return jsonify(events), 200

# GET a single event by id
@app.route("/events/<int:event_id>", methods=["GET"])
def get_event(event_id):
    event = find_event(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404
    return jsonify(event), 200

# POST - create a new event
@app.route("/events", methods=["POST"])
def create_event():
    global next_id
    data = request.get_json()

    # Validate required field
    if not data or "title" not in data:
        return jsonify({"error": "title is required"}), 400

    new_event = {
        "id": next_id,
        "title": data["title"],
        "description": data.get("description", ""),
        "date": data.get("date", ""),
        "location": data.get("location", "")
    }
    events.append(new_event)
    next_id += 1
    return jsonify(new_event), 201

# PATCH - update an existing event (partial update)
@app.route("/events/<int:event_id>", methods=["PATCH"])
def update_event(event_id):
    event = find_event(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "No update data provided"}), 400

    # Update only allowed fields that are present in the request
    allowed_fields = ["title", "description", "date", "location"]
    for field in allowed_fields:
        if field in data:
            event[field] = data[field]

    return jsonify(event), 200

# DELETE - remove an event
@app.route("/events/<int:event_id>", methods=["DELETE"])
def delete_event(event_id):
    event = find_event(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404

    events.remove(event)
    return jsonify({"message": "Event deleted successfully"}), 200

if __name__ == "__main__":
    app.run(debug=True)