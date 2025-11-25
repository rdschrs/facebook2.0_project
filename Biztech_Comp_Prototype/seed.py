from app import app, db, Event, User, ForumPost
from datetime import datetime, timedelta
import random

# --- IMAGES ---
# High quality Unsplash IDs for realistic demo vibes
party_imgs = [
    "https://images.unsplash.com/photo-1541532713592-79a0317b6b77?w=800&q=80", # Party crowd
    "https://images.unsplash.com/photo-1514525253440-b393452e8d26?w=800&q=80", # Club lighting
    "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=800&q=80", # Event crowd
]
study_imgs = [
    "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=800&q=80", # Library
    "https://images.unsplash.com/photo-1523240795612-9a054b0db644?w=800&q=80", # Friends studying
    "https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?w=800&q=80", # Books
]
sport_imgs = [
    "https://images.unsplash.com/photo-1526304640152-d4619684e484?w=800&q=80", # Soccer
    "https://images.unsplash.com/photo-1541534741688-6078c6bfb5c5?w=800&q=80", # Gym/Sport
]
dorm_imgs = [
    "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?w=800&q=80", # Hostel/Dorm vibe
    "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800&q=80", # Friends hanging out
]

def get_img(category):
    if category == 'Social' or category == 'Club': return random.choice(party_imgs)
    if category == 'Academic': return random.choice(study_imgs)
    if category == 'Sports': return random.choice(sport_imgs)
    return random.choice(dorm_imgs)

# --- DATA ---

def seed_data():
    with app.app_context():
        print("🗑️  Cleaning old data...")
        db.drop_all()
        db.create_all()

        # 1. CREATE USERS
        print("👤 Creating Users...")
        users = [
            User(username="Eng_Wizard", email="eng@ubc.ca", faculty="Engineering", residence="Place Vanier", year_level="1"),
            User(username="Arts_Lover", email="arts@ubc.ca", faculty="Arts", residence="Commuter", year_level="3"),
            User(username="Sauder_Bro", email="biz@ubc.ca", faculty="Business", residence="Walter Gage", year_level="4+"),
            User(username="Science_Whiz", email="sci@ubc.ca", faculty="Science", residence="Totem Park", year_level="2"),
        ]
        for u in users:
            u.set_password("password")
            db.session.add(u)
        db.session.commit()

        # 2. CREATE EVENTS
        print("🎉 Creating Events...")
        
        # Base date (today)
        now = datetime.now()

        events_data = [
            # ENGINEERING EVENTS
            {"title": "UBC Engineering Fizz Party", "loc": "The Pit Pub", "cat": "Social", "fac": "Engineering", "res": "All", "desc": "The legendary Fizz party is back. Tickets $10 at the door. Come meet other engineers!", "days": 2},
            {"title": "Mech 2 Hackathon", "loc": "CEME Building", "cat": "Academic", "fac": "Engineering", "res": "All", "desc": "24 hours to build a robot. Pizza provided by EUS.", "days": 5},
            
            # FIRST YEAR / RESIDENCE EVENTS
            {"title": "Place Vanier Floor Mixer", "loc": "Vanier Commons", "cat": "FirstYear", "fac": "All", "res": "Place Vanier", "desc": "Free pizza and board games for all Vanier residents. Come meet your neighbors!", "days": 1},
            {"title": "Totem Park Movie Night", "loc": "Totem Ballroom", "cat": "FirstYear", "fac": "All", "res": "Totem Park", "desc": "Watching 'Interstellar'. Popcorn provided. Bring your own blanket.", "days": 3},
            
            # ARTS & BUSINESS
            {"title": "Sauder Networking Night", "loc": "Henry Angus CPA Hall", "cat": "Academic", "fac": "Business", "res": "All", "desc": "Meet recruiters from Deloitte, KPMG, and more. Business formal attire required.", "days": 4},
            {"title": "Buchanan Tower Art Sale", "loc": "Buchanan Courtyard", "cat": "Creative", "fac": "Arts", "res": "All", "desc": "Support local student artists. Prints, stickers, and pottery for sale.", "days": 6},
            
            # GENERAL / SOCIAL
            {"title": "Thunderbirds vs. Trinity Western", "loc": "Thunderbird Stadium", "cat": "Sports", "fac": "All", "res": "All", "desc": "Homecoming soccer game! Free entry with student ID. Wear blue and gold.", "days": 7},
            {"title": "Storm the Wall Info Session", "loc": "SRC", "cat": "Active", "fac": "All", "res": "All", "desc": "Learn how to participate in UBC's biggest intramural event.", "days": 10},
            {"title": "Gage Residence Rooftop Party", "loc": "Gage South Tower", "cat": "Social", "fac": "All", "res": "Walter Gage", "desc": "Exclusive for Gage residents. Best view on campus.", "days": 1},
            {"title": "Chem 121 Exam Cram", "loc": "IKB Library Rm 302", "cat": "Academic", "fac": "Science", "res": "All", "desc": "Reviewing stoichiometry and thermodynamics. Bring coffee.", "days": 2},
        ]

        for e in events_data:
            new_event = Event(
                title=e["title"],
                location=e["loc"],
                category=e["cat"],
                target_faculty=e["fac"],
                target_residence=e["res"],
                description=e["desc"],
                date_time=now + timedelta(days=e["days"]),
                image_url=get_img(e["cat"]),
                rsvp_count=random.randint(5, 120) # Fake social proof
            )
            db.session.add(new_event)
        
        db.session.commit()

        # 3. CREATE FORUM POSTS
        print("💬 Creating Forum Posts...")
        
        posts_data = [
            {"title": "Best quiet spots in IKB?", "content": "I need to study for midterms but the main floor is too loud. Any secret spots?", "u": 1, "cat": "Academic"},
            {"title": "Is the meal plan money refundable?", "content": "I have $500 left and the term ends in a week. Can I get cash back?", "u": 3, "cat": "Housing"},
            {"title": "Anyone want to form a jazz band?", "content": "I play saxophone and looking for a drummer and pianist. Casual jamming.", "u": 1, "cat": "Social"},
            {"title": "Wreck Beach sunset tonight", "content": "Who is going? Weather looks amazing.", "u": 2, "cat": "Social"},
            {"title": "Bird courses for Science students?", "content": "Need an easy GPA booster for next term. Considering ATSC 113.", "u": 3, "cat": "Academic"},
        ]

        for p in posts_data:
            post = ForumPost(
                title=p["title"],
                content=p["content"],
                user_id=p["u"],
                category=p["cat"],
                timestamp=now - timedelta(hours=random.randint(1, 48))
            )
            db.session.add(post)
        
        db.session.commit()
        print("✅ Database seeded successfully!")

if __name__ == '__main__':
    seed_data()