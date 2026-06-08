
"""
UPGRADED dashboard.py
Fully compatible with existing backend2 project

Features:
- Better dashboard statistics
- Real percentages
- Recent activity
- Media distribution
- Confidence analytics
"""

from collections import Counter
from datetime import datetime, timedelta

# ----------------------------------------------------
# IMPORTS
# ----------------------------------------------------
try:
    from .database import SessionLocal
    from .models import Detection
except:
    from database import SessionLocal
    from models import Detection


# ----------------------------------------------------
# HELPERS
# ----------------------------------------------------
def get_db():
    return SessionLocal()


def extract_user_id_from_token(token: str):
    if not token or not token.startswith("token_"):
        return None

    try:
        return int(token.replace("token_", ""))
    except:
        return None


def pct(part, whole):
    if whole == 0:
        return 0.0
    return round((part / whole) * 100, 2)


# ----------------------------------------------------
# REGISTER ROUTES
# ----------------------------------------------------
def register_dashboard_routes(app):

    @app.route("/dashboard/stats", methods=["GET"])
    def dashboard_stats():
        from flask import request, jsonify

        try:
            auth = request.headers.get("Authorization", "")

            if not auth.startswith("Bearer "):
                return jsonify({"error": "Missing token"}), 401

            token = auth.replace("Bearer ", "").strip()

            user_id = extract_user_id_from_token(token)

            if not user_id:
                return jsonify({"error": "Invalid token"}), 401

            db = get_db()

            try:
                detections = (
                    db.query(Detection)
                    .filter(Detection.user_id == user_id)
                    .all()
                )

                total = len(detections)

                # ----------------------------------------
                # EMPTY USER
                # ----------------------------------------
                if total == 0:
                    return jsonify({
                        "video": 0,
                        "face": 0,
                        "image": 0,
                        "audio": 0,
                        "document": 0,
                        "fake": 0,
                        "authentic": 0,
                        "uncertain": 0,
                        "real": 0,
                        "total": 0,
                        "accuracy": 0,
                        "precision": 0,
                        "recall": 0,
                        "f1_score": 0,
                        "avg_confidence": 0,
                        "recent_scans": 0,
                        "risk_rate": 0,
                        "media_distribution": {},
                        "last_scan": None
                    }), 200

                # ----------------------------------------
                # TYPE COUNTS
                # ----------------------------------------
                type_counter = Counter()

                # decision counts
                dec_counter = Counter()

                conf_vals = []

                recent_scans = 0
                last_scan = None

                seven_days_ago = datetime.utcnow() - timedelta(days=7)

                for d in detections:
                    dtype = str(d.type).lower()
                    decision = str(d.decision).lower()

                    type_counter[dtype] += 1
                    dec_counter[decision] += 1

                    if d.confidence_float is not None:
                        conf_vals.append(float(d.confidence_float))

                    # recent scans
                    if d.created_at and d.created_at >= seven_days_ago:
                        recent_scans += 1

                    if d.created_at:
                        if last_scan is None or d.created_at > last_scan:
                            last_scan = d.created_at

                # ----------------------------------------
                # COUNTS
                # ----------------------------------------
                fake_count = dec_counter["fake"]
                authentic_count = dec_counter["authentic"]
                uncertain_count = dec_counter["uncertain"]
                real_count = dec_counter["real"]

                # ----------------------------------------
                # SMART METRICS
                # ----------------------------------------
                avg_conf = round(
                    (sum(conf_vals) / len(conf_vals)) * 100, 2
                ) if conf_vals else 0

                # dashboard "accuracy"
                # higher confidence detections ratio
                high_conf = len([x for x in conf_vals if x >= 0.80])
                accuracy = pct(high_conf, total)

                # pseudo precision / recall for fake detection trend
                tp = fake_count
                fp = uncertain_count
                fn = real_count + authentic_count

                precision = round(
                    (tp / (tp + fp)) * 100, 2
                ) if (tp + fp) else 0

                recall = round(
                    (tp / (tp + fn)) * 100, 2
                ) if (tp + fn) else 0

                f1_score = round(
                    (2 * precision * recall / (precision + recall)), 2
                ) if (precision + recall) else 0

                risk_rate = pct(fake_count, total)

                media_distribution = {
                    k: pct(v, total)
                    for k, v in type_counter.items()
                }

                # ----------------------------------------
                # RESPONSE
                # ----------------------------------------
                return jsonify({
                    # original fields
                    "video": type_counter["video"],
                    "face": type_counter["face"],
                    "image": type_counter["image"],
                    "audio": type_counter["audio"],
                    "document": type_counter["document"],

                    "fake": fake_count,
                    "authentic": authentic_count,
                    "uncertain": uncertain_count,
                    "real": real_count,

                    "total": total,
                    "accuracy": accuracy,
                    "precision": precision,
                    "recall": recall,
                    "f1_score": f1_score,

                    # new fields
                    "avg_confidence": avg_conf,
                    "recent_scans": recent_scans,
                    "risk_rate": risk_rate,
                    "media_distribution": media_distribution,
                    "last_scan": (
                        last_scan.isoformat()
                        if last_scan else None
                    )
                }), 200

            finally:
                db.close()

        except Exception as e:
            return jsonify({"error": str(e)}), 500
