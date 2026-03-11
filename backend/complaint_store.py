import json
import os

FILE_PATH = "complaints.json"


def read_complaints():
    if not os.path.exists(FILE_PATH):
        return []

    with open(FILE_PATH, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def write_complaints(complaints):
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(complaints, f, indent=2)


def add_complaint(sender, description, user_id):
    complaints = read_complaints()

    complaints.append({
        "sender": sender,
        "description": description,
        "userId": user_id
    })

    write_complaints(complaints)
    return True


def get_all_complaints():
    return read_complaints()
