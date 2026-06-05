from flask import Flask, render_template, redirect, url_for, flash, request, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Integer, String, Text
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DB_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)

class Admin(db.Model):
    id = db.Column(Integer, primary_key=True)
    username = db.Column(String(80), unique=True, nullable=False)
    password_hash = db.Column(String(255), nullable=False)

class User(db.Model):
    id = db.Column(Integer, primary_key=True)
    username = db.Column(String(80), unique=True, nullable=False)
    email = db.Column(String(80), unique=True, nullable=False)
    password_hash = db.Column(String(255), nullable=False)

class Board(db.Model):
    id = db.Column(Integer, primary_key=True)
    user_id = db.Column(Integer, db.ForeignKey('user.id'))
    tasks = db.relationship('Task', backref='board', cascade='all, delete')
    user = db.relationship(User, backref='boards')
    board_name = db.Column(db.String(80), nullable=False)
    board_description = db.Column(db.String(255), nullable=False)
    board_kicker = db.Column(db.String(80), nullable=False)
    is_starred = db.Column(db.Boolean, default=False)
    is_archived = db.Column(db.Boolean, default=False)

class Task(db.Model):
    id = db.Column(Integer, primary_key=True)
    board_id = db.Column(Integer, db.ForeignKey('board.id'))
    task_title = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    priority = db.Column(db.String(20), default='Low')
    status = db.Column(db.String(80), default='To Do')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    assigned_user_id = db.Column(Integer, db.ForeignKey('user.id'))
    assigned_user = db.relationship(User, backref='assigned_tasks')

with app.app_context():
    db.create_all()
    db.session.commit()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
@login_required
def home():
    print('Home Route Hit')
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session.get('user_id'))
    boards = Board.query.filter_by(user_id=session['user_id'], is_archived=False).all()
    board_stats = []
    for board in boards:
        total_tasks = len(board.tasks)
        active_tasks = len([task for task in board.tasks if task.status == 'In Progress'])
        done_tasks = len([task for task in board.tasks if task.status == 'Done'])
        board_stats.append({
            'board': board,
            'total_tasks': total_tasks,
            'active_tasks': active_tasks,
            'done_tasks': done_tasks
        })
    return render_template('home.html', boards=boards, current_user=session.get('username'), board_stats=board_stats)

@app.route('/base')
@login_required
def base():
    return redirect(url_for('reports_overview'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form['password']
        login = request.form['login']
        user = User.query.filter((User.username == login) | (User.email == login)).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            flash ('Login successful', 'success')
            return redirect(url_for('home'))
        else:
            flash ('Login unsuccessful', 'error')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('register'))
        existing_user = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email=email).first()
        if existing_user or existing_email:
            flash('Username or email already exists, LogIn instead', 'error')
            return redirect(url_for('register'))
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256', salt_length=8)
        new_user = User(username=username, email=email, password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created successfully', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()
    flash('Logout successful', 'success')
    return redirect(url_for('login'))

@app.route('/board/<int:board_id>')
@login_required
def board(board_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))
    todo_count = len([task for task in board.tasks if task.status == 'To Do'])
    in_progress_count = len([task for task in board.tasks if task.status == 'In Progress'])
    done_count = len([task for task in board.tasks if task.status == 'Done'])

    return render_template('board.html', board=board, todo_count=todo_count,
                           in_progress_count=in_progress_count, done_count=done_count)

@app.route('/create_board', methods=['GET', 'POST'])
@login_required
def create_board():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        board_name = request.form['board_name']
        user_id = session.get('user_id')
        board_kicker = request.form['board_kicker']
        board_description = request.form['board_description']
        if not board_name:
            flash('Board name cannot be empty', 'error')
            return redirect(url_for('create_board'))
        new_board = Board(board_name=board_name, user_id=user_id, board_kicker=board_kicker, board_description=board_description)
        db.session.add(new_board)
        db.session.commit()
        flash('Board created successfully', 'success')
        return redirect(url_for('home'))
    return render_template('create_board.html')

@app.route('/create_task/<int:board_id>', methods=['GET', 'POST'])
@login_required
def create_task(board_id):
    board = Board.query.get(board_id)
    users = User.query.all()
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))

    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))

    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        task_title = request.form['title']
        board_id = board_id
        assigned_user_id = request.form.get('assigned_user_id')
        description = request.form['description']
        priority = request.form['priority']
        status = request.form['status']
        due_date_str = request.form['due_date']
        due_date = datetime.strptime(due_date_str,'%Y-%m-%d')
        new_task = Task(task_title=task_title, description=description, priority=priority,
                        status=status, due_date=due_date, board_id=board_id, assigned_user_id=assigned_user_id)
        db.session.add(new_task)
        db.session.commit()
        flash('Task created successfully', 'success')
        return redirect(url_for('board', board_id=board_id))

    return render_template('create_task.html', board=board, users=users)

@app.route('/move_task/<int:task_id>', methods=['POST'])
@login_required
def move_task(task_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    task = Task.query.get(task_id)
    if not task:
        flash('Task not found', 'error')
        return redirect(url_for('home'))
    task.status = request.form['status']
    db.session.commit()
    return redirect(url_for('board', board_id=task.board_id))

@app.route('/edit_task/<int:task_id>', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))
    task = Task.query.get(task_id)

    if not task:
        flash('Task not found', 'error')
        return redirect(url_for('home'))
    if request.method == 'POST':
        task.task_title = request.form['title']
        task.description = request.form['description']
        task.priority = request.form['priority']
        task.status = request.form['status']
        due_date_str = request.form['due_date']
        task.due_date = datetime.strptime(due_date_str,'%Y-%m-%d')
        db.session.commit()
        flash('Task updated successfully', 'success')
        return redirect(url_for('board', board_id=task.board_id))
    return render_template('edit_task.html', task=task)

@app.route('/edit_board/<int:board_id>', methods=['GET', 'POST'])
@login_required
def edit_board(board_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if request.method == 'POST':
        board.board_name = request.form['board_name']
        board.board_description = request.form['board_description']
        board.board_kicker = request.form['board_kicker']
        db.session.commit()
        flash('Board updated successfully', 'success')
        return redirect(url_for('home'))
    return render_template('edit_board.html', board=board)

@app.route('/delete_board/<int:board_id>', methods=['POST'])
@login_required
def delete_board(board_id):
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))
    db.session.delete(board)
    db.session.commit()
    flash('Board deleted successfully', 'success')
    return redirect(url_for('home'))

@app.route('/delete_task/<int:task_id>', methods=['POST'])
@login_required
def delete_task(task_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    task = Task.query.get(task_id)
    if not task:
        flash('Task not found', 'error')
        return redirect(url_for('home'))
    board_id = task.board_id
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted', 'success')
    return redirect(url_for('board', board_id=board_id))

@app.route('/backlog/<int:board_id>', methods=['GET', 'POST'])
@login_required
def backlog(board_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))
    today = datetime.utcnow()
    warning_date = today + timedelta(days=7)
    backlog_tasks = sorted(board.tasks, key=lambda task: (task.due_date is None, task.due_date or datetime.max))
    overdue_tasks = [task for task in backlog_tasks if task.due_date and task.due_date < today and task.status != 'Done']
    upcoming_tasks = [task for task in backlog_tasks if task.due_date and today <= task.due_date <= warning_date and task.status != 'Done']
    return render_template('backlog.html', board=board, backlog_tasks=backlog_tasks, overdue_tasks=overdue_tasks,
                           upcoming_tasks=upcoming_tasks)

@app.route('/timeline/<int:board_id>')
@login_required
def timeline(board_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))
    timeline_tasks = sorted(board.tasks, key=lambda task: (task.due_date is None, task.due_date or datetime.max))
    return render_template('timeline.html', board=board, timeline_tasks=timeline_tasks)

@app.route('/reports')
@login_required
def reports_overview():
    user_id = session['user_id']
    boards = Board.query.filter_by(user_id=user_id).all()
    active_boards = [board for board in boards if not board.is_archived]
    archived_boards = [board for board in boards if board.is_archived]
    starred_boards_list = [board for board in boards if board.is_starred]
    tasks = [task for board in boards for task in board.tasks]
    today = datetime.utcnow()
    warning_date = today + timedelta(days=7)
    report_stats = {
        'total_boards': len(boards),
        'active_boards': len(active_boards),
        'archived_boards': len(archived_boards),
        'starred_boards': len(starred_boards_list),
        'total_tasks': len(tasks),
        'in_progress_tasks': len([task for task in tasks if task.status == 'In Progress']),
        'done_tasks': len([task for task in tasks if task.status == 'Done']),
        'overdue_tasks': len([task for task in tasks if task.due_date and task.due_date < today and task.status != 'Done']),
        'upcoming_tasks': len([task for task in tasks if task.due_date and today <= task.due_date <= warning_date and task.status != 'Done'])
    }
    return render_template('reports_overview.html', report_stats=report_stats, boards=active_boards)

@app.route('/reports/active_boards')
@login_required
def reports_active_boards():
    boards = Board.query.filter_by(user_id=session['user_id'], is_archived=False).all()
    board_stats = []
    for board in boards:
        board_stats.append({
            'board': board,
            'total_tasks': len(board.tasks),
            'active_tasks': len([task for task in board.tasks if task.status == 'In Progress']),
            'done_tasks': len([task for task in board.tasks if task.status == 'Done'])
        })
    return render_template('reports_active_boards.html', board_stats=board_stats)

@app.route('/reports/my_tasks')
@login_required
def reports_my_tasks():
    tasks = Task.query.filter_by(assigned_user_id=session['user_id']).all()
    tasks = sorted(tasks, key=lambda task: (task.due_date is None, task.due_date or datetime.max))
    return render_template('reports_my_tasks.html', tasks=tasks)

@app.route('/reports/settings')
@login_required
def reports_settings():
    user = User.query.get(session['user_id'])
    total_boards = Board.query.filter_by(user_id=session['user_id']).count()
    assigned_tasks = Task.query.filter_by(assigned_user_id=session['user_id']).count()
    return render_template('reports_settings.html', user=user, total_boards=total_boards,
        assigned_tasks=assigned_tasks)

@app.route('/toggle_star/<int:board_id>', methods=['POST'])
@login_required
def toggle_star(board_id):
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))
    board.is_starred = not board.is_starred
    db.session.commit()
    return redirect(url_for('home'))

@app.route('/toggle_archive/<int:board_id>', methods=['POST'])
@login_required
def toggle_archive(board_id):
    board = Board.query.get(board_id)
    if not board:
        flash('Board not found', 'error')
        return redirect(url_for('home'))
    if board.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('home'))
    board.is_archived = not board.is_archived
    db.session.commit()
    return redirect(url_for('home'))

@app.route('/starred_boards')
@login_required
def starred_boards():
    starred = Board.query.filter_by(user_id=session['user_id'], is_starred=True, is_archived=False).all()
    return render_template('starred_boards.html', boards=starred)

@app.route('/archived_boards')
@login_required
def archived_boards():
    archived = Board.query.filter_by(user_id=session['user_id'], is_archived=True).all()
    return render_template('archived_boards.html', boards=archived)



if __name__ == '__main__':
    app.run(debug=True, port=5007)