from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///school.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- МОДЕЛИ БАЗЫ ДАННЫХ ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='student')
    bio = db.Column(db.Text, default='Информация о себе пока не заполнена.')

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)

# --- ГЛАВНАЯ И ОБЫЧНЫЕ СТРАНИЦЫ ---
@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/home')
def home():
    return render_template('home.html')

# --- СТРАНИЦА НОВОСТЕЙ И ИВЕНТОВ ---
@app.route('/events', methods=['GET', 'POST'])
def events():
    if request.method == 'POST':
        title = request.form.get('title')
        text = request.form.get('text')

        if title and text:
            new_post = Post(title=title, text=text)
            db.session.add(new_post)
            db.session.commit()

        return redirect(url_for('events'))

    posts = Post.query.order_by(Post.id.desc()).all()
    return render_template('events.html', posts=posts)

@app.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    post_to_delete = Post.query.get_or_404(post_id)
    db.session.delete(post_to_delete)
    db.session.commit()
    return redirect(url_for('events'))

# --- АККАУНТ И АВТОРИЗАЦИЯ ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            return "Пользователь с таким именем уже существует!"
            
        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password_hash=hashed_pw)
        
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('profile'))
            
        return "Неверный логин или пароль!"
        
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        user.bio = request.form.get('bio')
        db.session.commit()
        return redirect(url_for('profile'))
        
    return render_template('profile.html', user=user)
# --- СТРАНИЦА ДНЕВНИКА ---
@app.route('/diaries')
def diaries():
    return render_template('diaries.html')


# --- ЗАПУСК ПРИЛОЖЕНИЯ ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

