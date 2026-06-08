"""
UPGRADED auth.py
Fully compatible with existing backend2 project

Features:
- Same token system: token_<user_id>
- Better signup/login validation
- Cleaner profile responses
- User history support
- Safe delete account
"""

import csv
import json
import hashlib
import hmac
import os
import re
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------
# IMPORTS
# ---------------------------------------------------
try:
    from .database import SessionLocal
    from .models import User, Detection
except:
    from database import SessionLocal
    from models import User, Detection


# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret")
ROOT_DIR = Path(__file__).resolve().parent.parent

SIGNUP_TEXT_FILE = ROOT_DIR / "user_signups.txt"
SIGNUP_CSV_FILE = ROOT_DIR / "user_signups.csv"
SIGNUP_JSON_FILE = ROOT_DIR / "user_signups.json"

LOGOUT_BLACKLIST = set()


# ---------------------------------------------------
# DB
# ---------------------------------------------------
def get_db():
    return SessionLocal()


# ---------------------------------------------------
# TOKEN
# ---------------------------------------------------
def make_token(user_id):
    return f"token_{user_id}"


def extract_user_id_from_token(token):
    if not token or not token.startswith("token_"):
        return None

    try:
        return int(token.replace("token_", ""))
    except:
        return None


def is_token_revoked(token):
    return token in LOGOUT_BLACKLIST


def validate_token(token):
    uid = extract_user_id_from_token(token)

    if not uid:
        return None

    if is_token_revoked(token):
        return None

    return uid


# ---------------------------------------------------
# PASSWORD
# ---------------------------------------------------
def hash_password(password):
    return hmac.new(
        SECRET_KEY.encode(),
        password.encode(),
        hashlib.sha256
    ).hexdigest()


def verify_password(plain, hashed):
    try:
        return hmac.compare_digest(
            hash_password(plain),
            hashed
        )
    except:
        return False


# ---------------------------------------------------
# FILE HELPERS
# ---------------------------------------------------
def ensure_files():
    ROOT_DIR.mkdir(parents=True, exist_ok=True)

    if not SIGNUP_TEXT_FILE.exists():
        SIGNUP_TEXT_FILE.write_text("", encoding="utf-8")

    if not SIGNUP_CSV_FILE.exists():
        with open(SIGNUP_CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "User ID",
                "Name",
                "Email",
                "Phone",
                "Password",
                "Signup Time"
            ])

    if not SIGNUP_JSON_FILE.exists():
        with open(SIGNUP_JSON_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)


def append_signup(record):
    ensure_files()

    # txt
    with open(SIGNUP_TEXT_FILE, "a", encoding="utf-8") as f:
        f.write("=" * 50 + "\n")
        for k, v in record.items():
            f.write(f"{k}: {v}\n")
        f.write("=" * 50 + "\n\n")

    # csv
    with open(SIGNUP_CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            record["user_id"],
            record["name"],
            record["email"],
            record["phone"],
            record["password"],
            record["signup_time"]
        ])

    # json
    try:
        with open(SIGNUP_JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                data = []
    except:
        data = []

    data.append(record)

    with open(SIGNUP_JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_profile_data(user_id=None, email=None):
    ensure_files()

    try:
        with open(SIGNUP_CSV_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                rid = row.get("User ID")
                remail = row.get("Email", "").lower().strip()

                if user_id and rid and int(rid) == int(user_id):
                    return row

                if email and remail == email.lower().strip():
                    return row
    except:
        pass

    return {}


# ---------------------------------------------------
# USER HELPERS
# ---------------------------------------------------
def get_user_by_email(email):
    db = get_db()

    try:
        return (
            db.query(User)
            .filter(User.email.ilike(email.lower().strip()))
            .first()
        )
    finally:
        db.close()


def get_user_by_id(uid):
    db = get_db()

    try:
        return db.query(User).filter(User.id == uid).first()
    finally:
        db.close()


# ---------------------------------------------------
# VALIDATION
# ---------------------------------------------------
def valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email or "") is not None


def valid_password(password):
    return password and len(password) >= 6


# ---------------------------------------------------
# ROUTES
# ---------------------------------------------------
def register_auth_routes(app):

    # -----------------------------------------------
    # SIGNUP
    # -----------------------------------------------
    @app.route("/auth/signup", methods=["POST"])
    def auth_signup():
        from flask import request, jsonify

        try:
            data = request.get_json() or {}

            name = data.get("name", "").strip()
            email = data.get("email", "").lower().strip()
            phone = data.get("phone", "").strip()
            password = data.get("password", "")

            if not all([name, email, phone, password]):
                return jsonify({"error": "Missing required fields"}), 400

            if not valid_email(email):
                return jsonify({"error": "Invalid email"}), 400

            if not valid_password(password):
                return jsonify({"error": "Password must be at least 6 characters"}), 400

            db = get_db()

            try:
                existing = (
                    db.query(User)
                    .filter(User.email.ilike(email))
                    .first()
                )

                if existing:
                    return jsonify({"error": "Email already registered"}), 400

                user = User(
                    email=email,
                    hashed_password=hash_password(password)
                )

                db.add(user)
                db.commit()
                db.refresh(user)

                record = {
                    "user_id": user.id,
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "password": password,
                    "signup_time": user.created_at.isoformat()
                }

                append_signup(record)

                return jsonify({
                    "message": "User registered successfully",
                    "user_id": user.id,
                    "token": make_token(user.id)
                }), 201
            finally:
                db.close()

        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # -----------------------------------------------
    # LOGIN
    # -----------------------------------------------
    @app.route("/auth/login", methods=["POST"])
    def auth_login():
        from flask import request, jsonify

        try:
            data = request.get_json() or {}

            email = data.get("email", "").lower().strip()
            password = data.get("password", "")

            user = get_user_by_email(email)

            if not user:
                return jsonify({"error": "Invalid credentials"}), 401

            if not verify_password(password, user.hashed_password):
                return jsonify({"error": "Invalid credentials"}), 401

            profile = get_profile_data(user.id, user.email)

            return jsonify({
                "message": "Login successful",
                "token": make_token(user.id),
                "user": {
                    "id": user.id,
                    "name": profile.get("Name", ""),
                    "email": user.email
                }
            }), 200

        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # -----------------------------------------------
    # LOGOUT
    # -----------------------------------------------
    @app.route("/auth/logout", methods=["POST"])
    def auth_logout():
        from flask import request, jsonify

        auth = request.headers.get("Authorization", "")

        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing token"}), 401

        token = auth.replace("Bearer ", "").strip()

        LOGOUT_BLACKLIST.add(token)

        return jsonify({"message": "Logout successful"}), 200

    # -----------------------------------------------
    # PROFILE
    # -----------------------------------------------
    @app.route("/auth/profile", methods=["GET"])
    def auth_profile():
        from flask import request, jsonify

        auth = request.headers.get("Authorization", "")

        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing token"}), 401

        token = auth.replace("Bearer ", "").strip()

        uid = validate_token(token)

        if not uid:
            return jsonify({"error": "Invalid token"}), 401

        user = get_user_by_id(uid)

        if not user:
            return jsonify({"error": "User not found"}), 404

        profile = get_profile_data(user.id, user.email)

        db = get_db()

        try:
            scans = (
                db.query(Detection.id)
                .filter(Detection.user_id == uid)
                .count()
            )
        finally:
            db.close()

        return jsonify({
            "id": user.id,
            "name": profile.get("Name", ""),
            "email": user.email,
            "phone": profile.get("Phone", ""),
            "created_at": user.created_at.isoformat(),
            "scan_count": scans
        }), 200

    # -----------------------------------------------
    # DELETE ACCOUNT
    # -----------------------------------------------
    @app.route("/auth/delete", methods=["POST"])
    def auth_delete():
        from flask import request, jsonify

        auth = request.headers.get("Authorization", "")

        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing token"}), 401

        token = auth.replace("Bearer ", "").strip()

        uid = validate_token(token)

        if not uid:
            return jsonify({"error": "Invalid token"}), 401

        db = get_db()

        try:
            user = db.query(User).filter(User.id == uid).first()

            if not user:
                return jsonify({"error": "User not found"}), 404

            db.delete(user)
            db.commit()

        finally:
            db.close()

        return jsonify({
            "message": "User deleted successfully",
            "user_id": uid
        }), 200

    # -----------------------------------------------
    # USER HISTORY is handled by `backend2/user_routes.py` to avoid duplicate route registration.
