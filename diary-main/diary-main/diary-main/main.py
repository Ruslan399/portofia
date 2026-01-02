from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

# -------------------- НАСТРОЙКИ --------------------
app = Flask(__name__)
app.secret_key = 'my_top_secret_123'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------- МОДЕЛИ --------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<User {self.email}>'


class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(300), nullable=False)
    text = db.Column(db.Text, nullable=False)
    user_email = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<Card {self.id}>'


# -------------------- АВТОРИЗАЦИЯ --------------------

@app.route('/', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        form_login = request.form['email']
        form_password = request.form['password']

        # ===== Задача №4: Проверка пользователя =====
        users_db = User.query.all()
        for user in users_db:
            if form_login == user.email and form_password == user.password:
                session['user_email'] = user.email
                return redirect('/index')
        error = 'Неправильно указан пользователь или пароль'

    return render_template('login.html', error=error)


@app.route('/reg', methods=['GET', 'POST'])
def reg():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if User.query.filter_by(email=email).first():
            return 'Пользователь уже существует'

        # ===== Задача №3: Запись пользователя в БД =====
        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect('/')

    return render_template('registration.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# -------------------- КАРТОЧКИ --------------------

@app.route('/index')
def index():
    if 'user_email' not in session:
        return redirect('/')

    email = session.get('user_email')
    cards = Card.query.filter_by(user_email=email).all()
    return render_template('index.html', cards=cards)


@app.route('/card/<int:id>')
def card(id):
    if 'user_email' not in session:
        return redirect('/')

    card = Card.query.get_or_404(id)
    if card.user_email != session['user_email']:
        return redirect('/index')

    return render_template('card.html', card=card)


@app.route('/create')
def create():
    if 'user_email' not in session:
        return redirect('/')

    return render_template('create_card.html')


@app.route('/form_create', methods=['POST'])
def form_create():
    if 'user_email' not in session:
        return redirect('/')

    email = session.get('user_email')
    card = Card(
        title=request.form['title'],
        subtitle=request.form['subtitle'],
        text=request.form['text'],
        user_email=email
    )
    db.session.add(card)
    db.session.commit()

    return redirect('/index')


# -------------------- ЗАПУСК --------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
