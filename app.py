"""
PyQuest - Python Language Learning Game
A gamified platform to learn Python programming in 100 levels.
Each email address = unique player with independent progress.
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json, os, math, re, hashlib
from datetime import datetime, timedelta
from functools import wraps
from levels_data import LEVELS

app = Flask(__name__)
app.secret_key = 'pyquest_secret_key_2026_college_project'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'user_data')
os.makedirs(DATA_DIR, exist_ok=True)

# ─── Multi-user helpers (email-based) ─────────────────────────────
def _email_key(email):
    """Turn an email into a safe, short filesystem key."""
    return hashlib.md5(email.lower().strip().encode()).hexdigest()

def _all_profiles_path():
    return os.path.join(DATA_DIR, 'profiles.json')

def _load_all_profiles():
    path = _all_profiles_path()
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return {}

def _save_all_profiles(profiles):
    with open(_all_profiles_path(), 'w') as f:
        json.dump(profiles, f, indent=2)

def get_current_email():
    """Return the logged-in email from the session, or None."""
    return session.get('user_email')

def get_user_profile():
    """Return the profile dict of the currently logged-in user, or None."""
    email = get_current_email()
    if not email:
        return None
    profiles = _load_all_profiles()
    return profiles.get(email)

def save_user_profile(email, profile):
    """Save / update a single user's profile inside profiles.json."""
    profiles = _load_all_profiles()
    profiles[email] = profile
    _save_all_profiles(profiles)

def login_required(f):
    """Decorator: redirect to /login if no user is logged in."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if get_current_email() is None:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.context_processor
def inject_profile():
    """Make the player profile available to all templates automatically."""
    return {'profile': get_user_profile()}

CATEGORIES = [
    {"name": "Python Basics", "icon": "🐍", "levels": "1-10", "color": "#00ff88"},
    {"name": "Control Flow", "icon": "🔀", "levels": "11-20", "color": "#7c3aed"},
    {"name": "Data Structures", "icon": "📦", "levels": "21-30", "color": "#f59e0b"},
    {"name": "Functions", "icon": "⚡", "levels": "31-40", "color": "#06b6d4"},
    {"name": "File Handling & Modules", "icon": "📁", "levels": "41-50", "color": "#ec4899"},
    {"name": "OOP Basics", "icon": "🏗️", "levels": "51-60", "color": "#10b981"},
    {"name": "Advanced OOP & Errors", "icon": "🛡️", "levels": "61-70", "color": "#8b5cf6"},
    {"name": "Advanced Python", "icon": "🚀", "levels": "71-80", "color": "#f43f5e"},
    {"name": "Python in Practice", "icon": "🌐", "levels": "81-90", "color": "#0ea5e9"},
    {"name": "Mastery & Projects", "icon": "👑", "levels": "91-100", "color": "#eab308"},
]

def _progress_path(email):
    """Return the progress file path for a given email."""
    return os.path.join(DATA_DIR, f'progress_{_email_key(email)}.json')

def _default_progress():
    return {
        "current_level": 1,
        "xp": 0,
        "streak": 0,
        "last_played": None,
        "levels_completed": {},
        "total_correct": 0,
        "total_questions": 0,
        "rank": "Beginner",
        "badges": [],
        "history": []
    }

def get_user_data():
    """Load the progress for the currently logged-in user."""
    email = get_current_email()
    if not email:
        return _default_progress()
    path = _progress_path(email)
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return _default_progress()

def save_user_data(data):
    """Save progress for the currently logged-in user."""
    email = get_current_email()
    if not email:
        return
    path = _progress_path(email)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def calculate_rank(xp):
    ranks = [
        (0, "🌱 Beginner"), (200, "📘 Learner"), (500, "💻 Coder"),
        (1000, "🔧 Developer"), (1800, "⚡ Skilled Dev"), (2800, "🏗️ Engineer"),
        (4000, "🚀 Senior Dev"), (5500, "🌟 Expert"), (7500, "👑 Master"),
        (10000, "🐍 Python Legend")
    ]
    rank = ranks[0][1]
    for threshold, r in ranks:
        if xp >= threshold:
            rank = r
    return rank

def check_streak(data):
    today = datetime.now().strftime('%Y-%m-%d')
    last = data.get('last_played')
    if last:
        last_date = datetime.strptime(last, '%Y-%m-%d')
        diff = (datetime.strptime(today, '%Y-%m-%d') - last_date).days
        if diff == 1:
            data['streak'] += 1
        elif diff > 1:
            data['streak'] = 1
    else:
        data['streak'] = 1
    data['last_played'] = today
    return data

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page – each unique email is a separate player."""
    # Already logged in? go home.
    if get_current_email() is not None:
        return redirect(url_for('home'))

    error = None
    form_data = None

    if request.method == 'POST':
        form_data = {
            'name': request.form.get('name', '').strip(),
            'email': request.form.get('email', '').strip().lower(),
            'contact': request.form.get('contact', '').strip(),
            'gender': request.form.get('gender', '').strip(),
            'age': request.form.get('age', '').strip(),
            'college': request.form.get('college', '').strip(),
        }

        # Basic validation
        if not all(form_data.values()):
            error = 'All fields are required. Please fill in every field.'
        elif not re.match(r'^[^@]+@[^@]+\.[^@]+$', form_data['email']):
            error = 'Please enter a valid e-mail address.'
        elif not re.match(r'^\d{10}$', form_data['contact']):
            error = 'Contact number must be exactly 10 digits.'
        elif not form_data['age'].isdigit() or not (10 <= int(form_data['age']) <= 99):
            error = 'Age must be between 10 and 99.'
        else:
            email = form_data['email']
            form_data['age'] = int(form_data['age'])

            # Check if this email already exists
            profiles = _load_all_profiles()
            is_new = email not in profiles

            # Save / update the profile
            form_data['registered_at'] = profiles.get(email, {}).get(
                'registered_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )
            form_data['last_login'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            save_user_profile(email, form_data)

            # Set session → this activates get_user_data() for this email
            session['user_email'] = email

            # New email? progress file won't exist → fresh start automatically
            return redirect(url_for('home'))

    return render_template('login.html', error=error, form_data=form_data)

@app.route('/logout')
def logout():
    """Clear session and go back to login."""
    session.pop('user_email', None)
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    data = get_user_data()
    return render_template('home.html', data=data, categories=CATEGORIES, total_levels=len(LEVELS))

@app.route('/how-to-play')
@login_required
def how_to_play():
    return render_template('how_to_play.html')

@app.route('/levels')
@login_required
def levels_map():
    data = get_user_data()
    return render_template('levels_map.html', data=data, levels=LEVELS, categories=CATEGORIES)

@app.route('/play/<int:level_num>')
@login_required
def play_level(level_num):
    if level_num < 1 or level_num > len(LEVELS):
        return redirect(url_for('home'))
    data = get_user_data()
    level = LEVELS[level_num - 1]
    return render_template('level.html', level=level, level_num=level_num, data=data, total_levels=len(LEVELS))

@app.route('/submit/<int:level_num>', methods=['POST'])
@login_required
def submit_level(level_num):
    if level_num < 1 or level_num > len(LEVELS):
        return redirect(url_for('home'))
    
    level = LEVELS[level_num - 1]
    questions = level['questions']
    correct = 0
    total = len(questions)
    answers = {}
    
    for i, q in enumerate(questions):
        user_ans = request.form.get(f'q{i}')
        correct_ans = str(q['answer'])
        answers[i] = {'selected': user_ans, 'correct': correct_ans, 'is_correct': user_ans == correct_ans}
        if user_ans == correct_ans:
            correct += 1
    
    score = round((correct / total) * 100)
    stars = 1 if score >= 40 else 0
    if score >= 70: stars = 2
    if score >= 90: stars = 3
    
    xp_earned = correct * 15 + (10 if score == 100 else 0)
    passed = score >= 40
    
    data = get_user_data()
    data = check_streak(data)
    
    prev_best = data['levels_completed'].get(str(level_num), {}).get('score', 0)
    
    if passed:
        level_data = data['levels_completed'].get(str(level_num), {})
        if score > level_data.get('score', 0):
            data['levels_completed'][str(level_num)] = {
                'score': score, 'stars': stars, 'xp': xp_earned,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
                'correct': correct, 'total': total
            }
        if level_num >= data['current_level']:
            data['current_level'] = level_num + 1
        data['xp'] += xp_earned
        data['total_correct'] += correct
        data['total_questions'] += total
        data['rank'] = calculate_rank(data['xp'])
        
        badge_checks = {
            1: "🎯 First Step", 10: "🔟 Double Digits", 25: "🌟 Quarter Century",
            50: "🏆 Halfway Hero", 75: "💎 Diamond Player", 100: "👑 Python Master"
        }
        completed_count = len(data['levels_completed'])
        for threshold, badge in badge_checks.items():
            if completed_count >= threshold and badge not in data.get('badges', []):
                data['badges'].append(badge)
        
        data['history'].append({
            'level': level_num, 'score': score, 'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'title': level['title']
        })
    
    save_user_data(data)
    
    messages = {
        3: ["🌟 PERFECT SCORE! You're absolutely brilliant!", "🔥 Outstanding! You're a Python prodigy!", "💯 Flawless victory! Keep this energy going!"],
        2: ["👏 Great job! You really understand this concept!", "💪 Well done! You're making excellent progress!", "🎯 Impressive! Just a bit more practice for perfection!"],
        1: ["✅ You passed! Review the material to improve!", "📚 Good start! Practice makes perfect!", "🌱 Keep growing! You'll master this soon!"],
        0: ["💪 Don't give up! Try again after reviewing!", "📖 Review the concept and come back stronger!", "🔄 Every expert was once a beginner. Try again!"]
    }
    import random
    msg = random.choice(messages[stars])
    
    return render_template('result.html', level=level, level_num=level_num, score=score,
                         stars=stars, correct=correct, total=total, xp_earned=xp_earned,
                         passed=passed, message=msg, answers=answers, data=data,
                         prev_best=prev_best, total_levels=len(LEVELS))

@app.route('/dashboard')
@login_required
def dashboard():
    data = get_user_data()
    completed = len(data['levels_completed'])
    total = len(LEVELS)
    progress = round((completed / total) * 100, 1)
    accuracy = round((data['total_correct'] / data['total_questions'] * 100), 1) if data['total_questions'] > 0 else 0
    
    cat_progress = []
    for i, cat in enumerate(CATEGORIES):
        start = i * 10 + 1
        end = start + 9
        done = sum(1 for l in range(start, end + 1) if str(l) in data['levels_completed'])
        cat_progress.append({'name': cat['name'], 'icon': cat['icon'], 'done': done,
                           'total': 10, 'percent': done * 10, 'color': cat['color']})
    
    recent = sorted(data.get('history', []), key=lambda x: x['date'], reverse=True)[:10]
    
    return render_template('dashboard.html', data=data, completed=completed, total=total,
                         progress=progress, accuracy=accuracy, cat_progress=cat_progress,
                         recent=recent, categories=CATEGORIES)

@app.route('/reset', methods=['POST'])
@login_required
def reset_game():
    email = get_current_email()
    path = _progress_path(email)
    if os.path.exists(path):
        os.remove(path)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
    