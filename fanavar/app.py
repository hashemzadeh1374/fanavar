from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, g
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, verify_jwt_in_request, get_jwt
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///site.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', app.config['SECRET_KEY'])

db = SQLAlchemy(app)
jwt = JWTManager(app)


class User(db.Model):
	"""
	مدل کاربر با قابلیت‌های پیشرفته ORM
	"""
	__tablename__ = 'users'
	
	id = db.Column(db.Integer, primary_key=True)
	email = db.Column(db.String(255), unique=True, nullable=False, index=True)
	username = db.Column(db.String(150), unique=True, nullable=False, index=True)
	password_hash = db.Column(db.String(256), nullable=False)
	created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
	updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
	is_active = db.Column(db.Boolean, default=True, nullable=False)
	
	# روابط (Relationships)
	tasks = db.relationship('Task', backref='user', lazy='dynamic', cascade='all, delete-orphan')
	
	def __repr__(self):
		return f'<User {self.username}>'
	
	def to_dict(self):
		"""تبدیل مدل به دیکشنری برای JSON"""
		return {
			'id': self.id,
			'username': self.username,
			'email': self.email,
			'created_at': self.created_at.isoformat() if self.created_at else None,
			'is_active': self.is_active
		}
	
	@classmethod
	def find_by_email_or_username(cls, identifier):
		"""پیدا کردن کاربر با ایمیل یا نام کاربری"""
		identifier = (identifier or '').strip().lower()
		if not identifier:
			return None
		return cls.query.filter(
			(db.func.lower(cls.username) == identifier) | 
			(db.func.lower(cls.email) == identifier)
		).first()


class Task(db.Model):
	"""
	مدل تسک با قابلیت‌های پیشرفته ORM
	"""
	__tablename__ = 'tasks'
	
	id = db.Column(db.Integer, primary_key=True)
	title = db.Column(db.String(200), nullable=False)
	description = db.Column(db.Text, nullable=True)
	completed = db.Column(db.Boolean, default=False, nullable=False, index=True)
	priority = db.Column(db.Integer, default=1, nullable=False)  # 1=کم، 2=متوسط، 3=زیاد
	due_date = db.Column(db.DateTime, nullable=True)
	created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
	updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
	user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
	
	# ایندکس‌های ترکیبی برای بهبود عملکرد
	__table_args__ = (
		db.Index('idx_user_completed', 'user_id', 'completed'),
		db.Index('idx_user_priority', 'user_id', 'priority'),
	)
	
	def __repr__(self):
		return f'<Task {self.title}>'
	
	def to_dict(self):
		"""تبدیل مدل به دیکشنری برای JSON"""
		return {
			'id': self.id,
			'title': self.title,
			'description': self.description,
			'completed': self.completed,
			'priority': self.priority,
			'due_date': self.due_date.isoformat() if self.due_date else None,
			'created_at': self.created_at.isoformat() if self.created_at else None,
			'updated_at': self.updated_at.isoformat() if self.updated_at else None,
			'user_id': self.user_id
		}
	
	@classmethod
	def get_user_tasks(cls, user_id, completed=None, priority=None):
		"""دریافت تسک‌های کاربر با فیلتر"""
		query = cls.query.filter_by(user_id=user_id)
		
		if completed is not None:
			query = query.filter_by(completed=completed)
		
		if priority is not None:
			query = query.filter_by(priority=priority)
		
		return query.order_by(cls.priority.desc(), cls.created_at.desc()).all()


# Initialize database on startup (Flask 3 compatible)
with app.app_context():
	db.create_all()
# =============================
# JWT Middleware
# =============================

@app.before_request
def jwt_middleware():
    """
    میانافزار JWT: بررسی توکن در درخواست‌های API
    """
    # فقط برای مسیرهای API اجرا شود
    if request.path.startswith('/api/'):
        # مسیرهای احراز هویت نیاز به توکن ندارند
        if request.path in ['/api/auth/register', '/api/auth/login']:
            return None
            
        # بررسی وجود هدر Authorization
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Authorization header missing"}), 401
            
        # بررسی فرمت Bearer token
        if not auth_header.startswith('Bearer '):
            return jsonify({"error": "Invalid authorization format"}), 401
            
        token = auth_header.split(' ')[1]
        
        try:
            # بررسی و decode توکن
            verify_jwt_in_request()
            
            # دریافت اطلاعات کاربر از توکن
            user_id = get_jwt_identity()
            if not user_id:
                return jsonify({"error": "Invalid token"}), 401
                
            # پیدا کردن کاربر در دیتابیس
            user = User.query.get(int(user_id))
            if not user:
                return jsonify({"error": "User not found"}), 401
                
            # قرار دادن اطلاعات کاربر در g (global context)
            g.current_user = user
            g.user_id = user.id
            
        except Exception as e:
            return jsonify({"error": "Invalid or expired token"}), 401
    
    return None


# =============================
# RESTful JSON API (JWT-based)
# =============================

# این تابع دیگر نیاز نیست چون در مدل User تعریف شده


@app.post('/api/auth/register')
def api_register():
	data = request.get_json(silent=True) or {}
	email = (data.get('email') or '').strip().lower()
	username = (data.get('username') or '').strip()
	password = data.get('password') or ''

	if not email or not username or not password:
		return jsonify({"error": "email, username, password are required"}), 400

	existing = User.query.filter((User.email == email) | (User.username == username)).first()
	if existing:
		return jsonify({"error": "email or username already exists"}), 409

	password_hash = generate_password_hash(password)
	user = User(email=email, username=username, password_hash=password_hash)
	db.session.add(user)
	db.session.commit()
	return jsonify({"message": "User registered", "user": user.to_dict()}), 201


@app.post('/api/auth/login')
def api_login():
	data = request.get_json(silent=True) or {}
	identifier = (data.get('usernameOrEmail') or '').strip()
	password = data.get('password') or ''
	if not identifier or not password:
		return jsonify({"error": "usernameOrEmail and password are required"}), 400

	user = User.find_by_email_or_username(identifier)
	if not user or not check_password_hash(user.password_hash, password):
		return jsonify({"error": "invalid credentials"}), 401

	token = create_access_token(identity=str(user.id))
	return jsonify({
		"token": token,
		"user": user.to_dict()
	}), 200


@app.get('/api/tasks')
def api_get_tasks():
	"""
	دریافت لیست تسک‌های کاربر با فیلترهای پیشرفته
	میانافزار JWT اطلاعات کاربر را در g.current_user قرار داده است
	"""
	user = g.current_user  # از میانافزار JWT
	
	# دریافت پارامترهای فیلتر از query string
	completed = request.args.get('completed')
	priority = request.args.get('priority')
	
	# تبدیل string به boolean/int
	if completed is not None:
		completed = completed.lower() in ['true', '1', 'yes']
	if priority is not None:
		try:
			priority = int(priority)
		except ValueError:
			priority = None
	
	# استفاده از متد کلاس برای دریافت تسک‌ها
	tasks = Task.get_user_tasks(user.id, completed=completed, priority=priority)
	
	return jsonify([task.to_dict() for task in tasks]), 200


@app.post('/api/tasks')
def api_create_task():
	"""
	ایجاد تسک جدید برای کاربر با فیلدهای پیشرفته
	میانافزار JWT اطلاعات کاربر را در g.current_user قرار داده است
	"""
	user = g.current_user  # از میانافزار JWT
	data = request.get_json(silent=True) or {}
	
	title = (data.get('title') or '').strip()
	if not title:
		return jsonify({"error": "title is required"}), 400
	
	# فیلدهای اختیاری
	description = data.get('description', '').strip() or None
	priority = data.get('priority', 1)
	due_date_str = data.get('due_date')
	
	# اعتبارسنجی اولویت
	if priority not in [1, 2, 3]:
		priority = 1
	
	# پردازش تاریخ
	due_date = None
	if due_date_str:
		try:
			due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
		except ValueError:
			return jsonify({"error": "Invalid due_date format. Use ISO format."}), 400
	
	task = Task(
		title=title,
		description=description,
		priority=priority,
		due_date=due_date,
		user_id=user.id
	)
	
	db.session.add(task)
	db.session.commit()
	return jsonify(task.to_dict()), 201


@app.put('/api/tasks/<int:task_id>')
def api_update_task(task_id: int):
	"""
	ویرایش تسک کاربر با فیلدهای پیشرفته
	میانافزار JWT اطلاعات کاربر را در g.current_user قرار داده است
	"""
	user = g.current_user  # از میانافزار JWT
	task = Task.query.get_or_404(task_id)
	if task.user_id != user.id:
		return jsonify({"error": "not found"}), 404
	
	data = request.get_json(silent=True) or {}
	
	# به‌روزرسانی فیلدها
	if 'title' in data:
		title = (data['title'] or '').strip()
		if title:
			task.title = title
		else:
			return jsonify({"error": "title cannot be empty"}), 400
	
	if 'description' in data:
		task.description = (data['description'] or '').strip() or None
	
	if 'completed' in data:
		task.completed = bool(data['completed'])
	
	if 'priority' in data:
		priority = data['priority']
		if priority in [1, 2, 3]:
			task.priority = priority
		else:
			return jsonify({"error": "priority must be 1, 2, or 3"}), 400
	
	if 'due_date' in data:
		due_date_str = data['due_date']
		if due_date_str:
			try:
				task.due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
			except ValueError:
				return jsonify({"error": "Invalid due_date format. Use ISO format."}), 400
		else:
			task.due_date = None
	
	db.session.commit()
	return jsonify(task.to_dict()), 200


@app.delete('/api/tasks/<int:task_id>')
def api_delete_task(task_id: int):
	"""
	حذف تسک کاربر
	میانافزار JWT اطلاعات کاربر را در g.current_user قرار داده است
	"""
	user = g.current_user  # از میانافزار JWT
	task = Task.query.get_or_404(task_id)
	if task.user_id != user.id:
		return jsonify({"error": "not found"}), 404
	db.session.delete(task)
	db.session.commit()
	return ('', 204)


@app.get('/api/profile')
def api_get_profile():
	"""
	دریافت اطلاعات پروفایل کاربر
	این route برای تست میانافزار JWT است
	"""
	user = g.current_user  # از میانافزار JWT
	return jsonify({
		"user": user.to_dict(),
		"message": "میانافزار JWT به درستی کار می‌کند!"
	}), 200


@app.get('/api/tasks/stats')
def api_get_task_stats():
	"""
	دریافت آمار تسک‌های کاربر
	"""
	user = g.current_user  # از میانافزار JWT
	
	# آمار کلی
	total_tasks = Task.query.filter_by(user_id=user.id).count()
	completed_tasks = Task.query.filter_by(user_id=user.id, completed=True).count()
	pending_tasks = total_tasks - completed_tasks
	
	# آمار بر اساس اولویت
	high_priority = Task.query.filter_by(user_id=user.id, priority=3).count()
	medium_priority = Task.query.filter_by(user_id=user.id, priority=2).count()
	low_priority = Task.query.filter_by(user_id=user.id, priority=1).count()
	
	# تسک‌های نزدیک به موعد (7 روز آینده)
	from datetime import timedelta
	seven_days_later = datetime.utcnow() + timedelta(days=7)
	upcoming_tasks = Task.query.filter(
		Task.user_id == user.id,
		Task.due_date.isnot(None),
		Task.due_date <= seven_days_later,
		Task.completed == False
	).count()
	
	return jsonify({
		"total_tasks": total_tasks,
		"completed_tasks": completed_tasks,
		"pending_tasks": pending_tasks,
		"completion_rate": round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2),
		"priority_breakdown": {
			"high": high_priority,
			"medium": medium_priority,
			"low": low_priority
		},
		"upcoming_tasks": upcoming_tasks
	}), 200


@app.route('/')
def index():
	return render_template('index.html', title='شرکت فناور سلامت ایساتیس')


@app.route('/register', methods=['GET', 'POST'])
def register():
	if request.method == 'POST':
		email = request.form.get('email', '').strip().lower()
		username = request.form.get('username', '').strip()
		password = request.form.get('password', '')

		if not email or not username or not password:
			flash('لطفا همه فیلدها را پر کنید.', 'error')
			return redirect(url_for('register'))

		existing = User.query.filter((User.email == email) | (User.username == username)).first()
		if existing:
			flash('ایمیل یا نام کاربری قبلاً ثبت شده است.', 'error')
			return redirect(url_for('register'))

		password_hash = generate_password_hash(password)
		user = User(
			email=email,
			username=username,
			password_hash=password_hash
		)
		db.session.add(user)
		db.session.commit()
		flash('ثبت نام با موفقیت انجام شد.', 'success')
		return redirect(url_for('index'))

	return render_template('register.html', title='ثبت نام')


@app.route('/tasks')
def tasks():
	# For demo, get first user's tasks (in real app, use session/login)
	user = User.query.first()
	if user:
		tasks = Task.query.filter_by(user_id=user.id).all()
	else:
		tasks = []
	return render_template('tasks.html', title='وظایف', tasks=tasks, user=user)


@app.route('/add_task', methods=['POST'])
def add_task():
	title = request.form.get('title', '').strip()
	if not title:
		flash('عنوان وظیفه را وارد کنید.', 'error')
		return redirect(url_for('tasks'))

	# For demo, use first user (in real app, use session/login)
	user = User.query.first()
	if not user:
		flash('کاربری یافت نشد.', 'error')
		return redirect(url_for('tasks'))

	task = Task(title=title, user_id=user.id)
	db.session.add(task)
	db.session.commit()
	flash('وظیفه جدید اضافه شد.', 'success')
	return redirect(url_for('tasks'))


@app.route('/toggle_task/<int:task_id>')
def toggle_task(task_id):
	task = Task.query.get_or_404(task_id)
	task.completed = not task.completed
	db.session.commit()
	flash('وضعیت وظیفه تغییر کرد.', 'success')
	return redirect(url_for('tasks'))


if __name__ == '__main__':
	import os as _os
	port = int(_os.environ.get('PORT', 5000))
	app.run(host='0.0.0.0', port=port, debug=True)
