from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from flask_login import UserMixin, LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hackathon-secret-key-change-this' 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///events.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Association Table
rsvps = db.Table('rsvps',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('event_id', db.Integer, db.ForeignKey('event.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200))
    faculty = db.Column(db.String(50)) 
    residence = db.Column(db.String(50))
    year_level = db.Column(db.String(20))
    social_points = db.Column(db.Integer, default=0)
    attending = db.relationship('Event', secondary=rsvps, lazy='subquery',
        backref=db.backref('attendees', lazy=True))
    
    def get_rank(self):
        if self.social_points >= 150: return "Campus Legend 🏆"
        if self.social_points >= 100: return "Socialite ⭐"
        if self.social_points >= 50: return "Rising Star 🚀"
        return "Newcomer 🌱"
    
    def get_next_rank_progress(self):
        if self.social_points >= 150: return 100
        return (self.social_points % 50) * 2

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date_time = db.Column(db.DateTime, nullable=False)
    category = db.Column(db.String(50))
    target_faculty = db.Column(db.String(50), default="All") 
    target_residence = db.Column(db.String(50), default="All")
    image_url = db.Column(db.String(300))
    rsvp_count = db.Column(db.Integer, default=0)

class ForumPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    author = db.relationship('User', backref=db.backref('posts', lazy=True))
    category = db.Column(db.String(50)) 

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROUTES ---

@app.route('/')
def home():
    calendar_events = []
    if current_user.is_authenticated:
        events = Event.query.filter(
            (Event.target_faculty == 'All') | 
            (Event.target_faculty == current_user.faculty) |
            (Event.target_residence == 'All') |
            (Event.target_residence == current_user.residence)
        ).order_by(Event.date_time).all()
        
        for event in current_user.attending:
            calendar_events.append({
                'title': event.title,
                'start': event.date_time.isoformat(),
                'color': '#002145',
                'url': '#'
            })
    else:
        events = Event.query.order_by(Event.date_time).all()

    return render_template('home_pro.html', events=events, calendar_events=calendar_events)

@app.route('/clubs')
def clubs():
    # Fetch actual events from DB to display inside Club Cards
    # We use basic keyword matching to find their events
    
    football_events = Event.query.filter(Event.title.contains("Football")).all()
    botany_events = Event.query.filter(Event.title.contains("Terrarium")).all()
    aus_events = Event.query.filter(Event.title.contains("Gingerbread")).all()
    pvra_events = Event.query.filter(Event.title.contains("Haunted")).all()

    # Define Clubs Data Structure (Hardcoded for Demo)
    clubs_data = [
        {
            "name": "Kinesiology (KUS)",
            "desc": "The official society for Kin students. We run sports, socials, and academic support.",
            "fee": 15.00,
            "members": 450,
            "img": "https://images.unsplash.com/photo-1599058945522-28d584b6f0ff?w=800&q=80",
            "events": football_events,
            "color": "bg-green-600"
        },
        {
            "name": "Botany Enthusiasts",
            "desc": "Plants, terrariums, and good vibes. Come grow with us!",
            "fee": 10.00,
            "members": 120,
            "img": "https://images.unsplash.com/photo-1466692476868-aef1dfb1e735?w=800&q=80",
            "events": botany_events,
            "color": "bg-emerald-600"
        },
        {
            "name": "Arts Undergraduate Society",
            "desc": "Representing over 14,000 students. Home of the best socials on campus.",
            "fee": 0.00,
            "members": 14000,
            "img": "https://images.unsplash.com/photo-1455587734955-081b22074882?w=800&q=80",
            "events": aus_events,
            "color": "bg-purple-600"
        },
        {
            "name": "PVRA (Place Vanier)",
            "desc": "Making residence life unforgettable for first years.",
            "fee": 5.00,
            "members": 800,
            "img": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?w=800&q=80",
            "events": pvra_events,
            "color": "bg-orange-600"
        }
    ]
    
    return render_template('clubs.html', clubs=clubs_data)

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@app.route('/setup')
def setup():
    db.drop_all()
    db.create_all()
    
    u1 = User(username="Arts_Student", email="arts@ubc.ca", faculty="Arts", residence="Commuter", year_level="3", social_points=110)
    u1.set_password("password")
    db.session.add(u1)
    
    u2 = User(username="Kin_Star", email="kin@ubc.ca", faculty="Kinesiology", residence="Place Vanier", year_level="1", social_points=40)
    u2.set_password("password")
    db.session.add(u2)
    
    events_data = [
        {"title": "KINtramurals Flag Football 🏈", "loc": "Vanier Outdoor Field", "cat": "Sports", "fac": "Kinesiology", "res": "Place Vanier", "desc": "Ready, set… KINtramurals Flag Football!", "days": 2, "img": "https://images.unsplash.com/photo-1520642399990-2598379685cb?w=800&q=80"},
        {"title": "PVRA Haunted House 👻", "loc": "Vanier Ballroom", "cat": "Social", "fac": "All", "res": "Place Vanier", "desc": "Enter if you dare 🕸️ PVRA Haunted House is back.", "days": 4, "img": "https://images.unsplash.com/photo-1508361001413-7a9dca21d08a?w=800&q=80"},
        {"title": "Holiday Terrarium Night 🌿", "loc": "CIRS Hydro Theatre", "cat": "Creative", "fac": "Science", "res": "All", "desc": "Join us for BEC's 4th annual terrarium night!", "days": 5, "img": "https://images.unsplash.com/photo-1463936575829-25148e1db1b8?w=800&q=80"},
        {"title": "Gingerbread & Lunch 🍪", "loc": "Arts Student Centre", "cat": "Social", "fac": "Arts", "res": "All", "desc": "Kick off the holiday season with a festive afternoon.", "days": 6, "img": "https://images.unsplash.com/photo-1607260533355-08181313a07a?w=800&q=80"}
    ]

    for e in events_data:
        new_event = Event(title=e["title"], location=e["loc"], category=e["cat"], target_faculty=e["fac"], target_residence=e["res"], description=e["desc"], date_time=datetime.now() + timedelta(days=e["days"]), image_url=e["img"], rsvp_count=random.randint(15, 80))
        db.session.add(new_event)
        
    db.session.commit()
    return "<h1>✅ Database Updated!</h1><p><a href='/'>Go Home</a></p>"

@app.route('/rsvp/<int:event_id>')
@login_required
def rsvp(event_id):
    event = Event.query.get_or_404(event_id)
    if event not in current_user.attending:
        current_user.attending.append(event)
        event.rsvp_count += 1
        current_user.social_points += 10
        db.session.commit()
        flash(f"RSVP Confirmed! +10 Social Points! 🌟")
    else:
        flash("You are already going!")
    return redirect(url_for('home'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('home'))
    if request.method == 'POST':
        if User.query.filter_by(email=request.form['email']).first(): return redirect(url_for('register'))
        new_user = User(username=request.form['username'], email=request.form['email'], faculty=request.form['faculty'], residence=request.form['residence'], year_level=request.form['year'])
        new_user.set_password(request.form['password'])
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('home'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('home'))
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and user.check_password(request.form['password']):
            login_user(user)
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/ra-dashboard', methods=['GET', 'POST'])
@login_required 
def dashboard():
    if request.method == 'POST':
        dt_obj = datetime.strptime(request.form['date_time'], '%Y-%m-%dT%H:%M')
        img = "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=800&q=80"
        new_event = Event(title=request.form['title'], location=request.form['location'], description=request.form['description'], date_time=dt_obj, category=request.form['category'], target_faculty=request.form.get('target_faculty', 'All'), image_url=img)
        db.session.add(new_event)
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('dashboard.html')

@app.route('/forum')
def forum():
    posts = ForumPost.query.order_by(ForumPost.timestamp.desc()).all()
    return render_template('forum.html', posts=posts)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)