
"""
UPGRADED user_routes.py
Fully compatible with backend2 project

Fixes:
- Detectionz typo
- wrong User.name / phone usage
- safe DB close
- proper history output
- token auth compatibility
"""

from collections import Counter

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
# HELPERS
# ---------------------------------------------------
def get_db():
    return SessionLocal()


def extract_user_id_from_token(token: str):
    if not token or not token.startswith("token_"):
        return None

    try:
        return int(token.replace("token_", ""))
    except:
        return None


def get_signup_profile(email):
    """
    Reads optional signup csv/json/text data if available.
    Keeps compatibility if name/phone not in User model.
    """
    try:
        import csv
        from pathlib import Path

        root = Path(__file__).resolve().parent.parent
        csv_file = root / "user_signups.csv"

        if csv_file.exists():
            with open(csv_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)

                for row in reader:
                    remail = row.get("Email", "").lower().strip()

                    if remail == email.lower().strip():
                        return {
                            "name": row.get("Name", ""),
                            "phone": row.get("Phone", "")
                        }
    except:
        pass

    return {
        "name": "",
        "phone": ""
    }


# ---------------------------------------------------
# ROUTES
# ---------------------------------------------------
def register_user_routes(app):

    # -----------------------------------------------
    # USER PROFILE + HISTORY
    # -----------------------------------------------
    @app.route("/user/profile", methods=["GET"])
    def user_profile():
        from flask import request, jsonify

        try:
            auth = request.headers.get("Authorization", "")

            if not auth.startswith("Bearer "):
                return jsonify({
                    "error": "Missing authorization token"
                }), 401

            token = auth.replace("Bearer ", "").strip()

            user_id = extract_user_id_from_token(token)

            if not user_id:
                return jsonify({
                    "error": "Invalid token"
                }), 401

            db = get_db()

            try:
                user = (
                    db.query(User)
                    .filter(User.id == user_id)
                    .first()
                )

                if not user:
                    return jsonify({
                        "error": "User not found"
                    }), 404

                # -----------------------------------
                # extra profile data
                # -----------------------------------
                profile = get_signup_profile(user.email)

                # -----------------------------------
                # detections
                # -----------------------------------
                detections = (
                    db.query(
                        Detection.id,
                        Detection.type,
                        Detection.decision,
                        Detection.confidence_float,
                        Detection.file_name,
                        Detection.created_at,
                    )
                    .filter(Detection.user_id == user_id)
                    .order_by(Detection.created_at.desc())
                    .all()
                )

                history = []

                type_counter = Counter()

                for detection_id, detection_type, detection_decision, confidence_float, file_name, created_at in detections:
                    dtype = str(detection_type).lower() if detection_type else "unknown"
                    type_counter[dtype] += 1

                    conf = (
                        float(confidence_float)
                        if confidence_float is not None
                        else 0.50
                    )

                    history.append({
                        "id": detection_id,
                        "type": dtype,
                        "decision": (
                            str(detection_decision).lower()
                            if detection_decision else "uncertain"
                        ),
                        "score": round(conf, 4),
                        "confidence": round(conf * 100, 2),
                        "created_at": (
                            created_at.isoformat()
                            if created_at else None
                        ),
                        "filename": (
                            file_name
                            if file_name
                            else f"{dtype}_{detection_id}"
                        ),
                        "risk_level": None
                    })

                # -----------------------------------
                # response
                # -----------------------------------
                return jsonify({
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "name": (
                            profile["name"]
                            or user.email.split("@")[0]
                        ),
                        "phone": (
                            profile["phone"]
                            or "Not provided"
                        ),
                        "created_at": (
                            user.created_at.isoformat()
                            if user.created_at else None
                        ),
                        "total_scans": len(history)
                    },

                    "history": history,

                    "stats": {
                        "total": len(history),
                        "face": type_counter["face"],
                        "image": type_counter["image"],
                        "video": type_counter["video"],
                        "audio": type_counter["audio"],
                        "document": type_counter["document"]
                    }
                }), 200

            finally:
                db.close()

        except Exception as e:
            return jsonify({
                "error": str(e)
            }), 500