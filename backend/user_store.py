import json
import os

FILE_PATH = "users.json"


def read_users():
    if not os.path.exists(FILE_PATH):
        return {}

    with open(FILE_PATH, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def write_users(users):
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def user_exists(user_key):
    users = read_users()
    return user_key in users


def add_user(name, email, phone, password_hash):
    users = read_users()

    user_key = email if email else phone

    users[user_key] = {
        "name": name,
        "email": email,
        "phone": phone,
        "password": password_hash
    }

    write_users(users)
    return True


def get_user(user_key):
    users = read_users()
    return users.get(user_key)
