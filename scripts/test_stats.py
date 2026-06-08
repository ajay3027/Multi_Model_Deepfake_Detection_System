import sys
from pathlib import Path

# Add backend2 to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'backend2'))

from database import SessionLocal, init_db
from models import Detection, User

# Initialize database
init_db()

# create or get user
db = SessionLocal()
user = db.query(User).first()
if not user:
    user = User(email='test2@example.com', hashed_password='test')
    db.add(user)
    db.commit()

# add one detection of each category for video
def add_det(cat):
    d = Detection(user_id=user.id, type='video', decision=cat, confidence='0.50')
    db.add(d)

for cat in ['real','authentic','uncertain','fake']:
    add_det(cat)
db.commit()

# get stats like get_dashboard_stats
detections = db.query(Detection).filter(Detection.user_id==user.id).all()
fake_count = len([d for d in detections if str(d.decision).lower()=='fake'])
authentic_count = len([d for d in detections if str(d.decision).lower()=='authentic'])
uncertain_count = len([d for d in detections if str(d.decision).lower()=='uncertain'])
real_count = len([d for d in detections if str(d.decision).lower()=='real'])
print('counts', real_count, authentic_count, uncertain_count, fake_count)
db.close()
