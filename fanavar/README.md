# شرکت فناور سلامت ایساتیس – Flask REST API

یک اپلیکیشن Flask پیشرفته با API RESTful، احراز هویت JWT، و ORM SQLAlchemy برای مدیریت کاربران و تسک‌ها.

## 🚀 **فهرست مطالب**
- [فناوری‌های استفاده شده](#فناوریهای-استفاده-شده)
- [پیش‌نیازها](#پیشنیازها)
- [نصب و راه‌اندازی](#نصب-و-راهاندازی)
- [اجرای پروژه](#اجرای-پروژه)
- [API Documentation](#api-documentation)
- [ساختار پروژه](#ساختار-پروژه)
- [مشکلات احتمالی](#مشکلات-احتمالی)

---

## 🛠️ **فناوری‌های استفاده شده**

### **Backend Framework**
- **Flask 3.0.3** - فریم‌ورک وب سبک و قدرتمند Python
- **Flask-SQLAlchemy 3.1.1** - ORM برای کار با دیتابیس
- **Flask-JWT-Extended 4.6.0** - احراز هویت JWT

### **Database**
- **SQLite** - دیتابیس سبک و فایل-محور (پیش‌فرض)
- **SQLAlchemy** - ORM پیشرفته با قابلیت‌های:
  - ایندکس‌های بهینه
  - روابط (Relationships)
  - Migrations
  - Query optimization

### **Security**
- **Werkzeug** - هش کردن امن رمز عبور
- **JWT (JSON Web Tokens)** - احراز هویت stateless
- **CORS** - کنترل دسترسی cross-origin

### **Development Tools**
- **Python 3.11+** - زبان برنامه‌نویسی
- **Virtual Environment** - محیط مجازی Python
- **pip** - مدیریت بسته‌ها

---

## 📋 **پیش‌نیازها**

### **سیستم عامل**
- **Windows 10/11** ✅ (تست شده)
- **macOS 10.15+** ✅
- **Ubuntu 20.04+** ✅

### **Python**
- **Python 3.11 یا بالاتر** (تست شده با Python 3.11)
- **pip** (معمولاً همراه Python نصب می‌شود)

### **بررسی نسخه Python**
```bash
python --version
# یا
python3 --version
```

---

## 🚀 **نصب و راه‌اندازی**

### **مرحله 1: کلون کردن پروژه**
```bash
# اگر پروژه را از Git کلون کرده‌اید
git clone <repository-url>
cd fanavar

# یا اگر فایل‌ها را مستقیماً دانلود کرده‌اید
# به پوشه fanavar بروید
```

### **مرحله 2: ایجاد محیط مجازی**
```bash
# Windows PowerShell
py -3 -m venv .venv

# Windows Command Prompt
python -m venv .venv

# macOS/Linux
python3 -m venv .venv
```

### **مرحله 3: فعال‌سازی محیط مجازی**

#### **Windows PowerShell:**
```powershell
.venv\Scripts\Activate.ps1
```

#### **Windows Command Prompt:**
```cmd
.venv\Scripts\activate.bat
```

#### **macOS/Linux:**
```bash
source .venv/bin/activate
```

**نتیجه موفق**: باید `(.venv)` در ابتدای خط ظاهر شود

### **مرحله 4: نصب وابستگی‌ها**
```bash
# اطمینان از فعال بودن محیط مجازی
pip install -r requirements.txt
```

**فایل requirements.txt شامل:**
```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Werkzeug==3.0.3
python-dotenv==1.0.1
Flask-JWT-Extended==4.6.0
```

---

## 🗄️ **اجرای دیتابیس**

### **دیتابیس SQLite**
- **نوع**: فایل-محور (نیاز به نصب جداگانه ندارد)
- **فایل**: `instance/site.db` (خودکار ایجاد می‌شود)
- **تنظیمات**: در `app.py` تعریف شده

### **تنظیمات دیتابیس**
```python
# در app.py
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///site.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
```

### **ایجاد جداول**
```python
# در app.py - خودکار اجرا می‌شود
with app.app_context():
    db.create_all()
```

**جداول ایجاد شده:**
- `users` - اطلاعات کاربران
- `tasks` - تسک‌های کاربران

---

## 🌐 **اجرای سرور**

### **مرحله 1: رفتن به پوشه پروژه**
```bash
cd fanavar
```

### **مرحله 2: فعال‌سازی محیط مجازی (اگر فعال نیست)**
```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate.bat

# macOS/Linux
source .venv/bin/activate
```

### **مرحله 3: اجرای برنامه**
```bash
python app.py
```

### **مرحله 4: تأیید اجرا**
باید این پیام‌ها را ببینید:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
 * Debugger is active!
 * Debugger PIN: XXX-XXX-XXX
```

### **مرحله 5: دسترسی به برنامه**
- **وب‌سایت**: `http://127.0.0.1:5000`
- **API**: `http://127.0.0.1:5000/api/...`

---

## 📚 **API Documentation**

### **🔐 احراز هویت**

#### **ثبت‌نام کاربر**
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "password123"
}
```

#### **ورود کاربر**
```http
POST /api/auth/login
Content-Type: application/json

{
  "usernameOrEmail": "username",
  "password": "password123"
}
```

**پاسخ موفق:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "username": "username",
    "email": "user@example.com",
    "created_at": "2024-09-03T20:00:00",
    "is_active": true
  }
}
```

### **📋 مدیریت تسک‌ها**

#### **دریافت لیست تسک‌ها**
```http
GET /api/tasks
Authorization: Bearer <JWT_TOKEN>
```

**پارامترهای فیلتر:**
- `?completed=true` - فقط تسک‌های تکمیل شده
- `?priority=3` - فقط تسک‌های با اولویت بالا
- `?completed=false&priority=2` - ترکیب فیلترها

#### **ایجاد تسک جدید**
```http
POST /api/tasks
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json

{
  "title": "عنوان تسک",
  "description": "توضیحات (اختیاری)",
  "priority": 3,
  "due_date": "2024-12-31T23:59:59"
}
```

**سطوح اولویت:**
- `1` - کم
- `2` - متوسط  
- `3` - زیاد

#### **ویرایش تسک**
```http
PUT /api/tasks/{task_id}
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json

{
  "title": "عنوان جدید",
  "completed": true,
  "priority": 2
}
```

#### **حذف تسک**
```http
DELETE /api/tasks/{task_id}
Authorization: Bearer <JWT_TOKEN>
```

### **👤 پروفایل و آمار**

#### **اطلاعات پروفایل**
```http
GET /api/profile
Authorization: Bearer <JWT_TOKEN>
```

#### **آمار تسک‌ها**
```http
GET /api/tasks/stats
Authorization: Bearer <JWT_TOKEN>
```

**پاسخ:**
```json
{
  "total_tasks": 10,
  "completed_tasks": 6,
  "pending_tasks": 4,
  "completion_rate": 60.0,
  "priority_breakdown": {
    "high": 3,
    "medium": 4,
    "low": 3
  },
  "upcoming_tasks": 2
}
```

---

## 📁 **ساختار پروژه**

```
fanavar/
├── app.py                 # فایل اصلی Flask
├── requirements.txt       # وابستگی‌های Python
├── README.md             # این فایل
├── .venv/                # محیط مجازی Python
├── instance/             # فایل‌های دیتابیس
│   └── site.db          # دیتابیس SQLite
└── templates/            # قالب‌های HTML
    ├── base.html
    ├── index.html
    ├── register.html
    └── tasks.html
```

---

## 🧪 **تست سریع API**

### **1. ثبت‌نام کاربر**
```bash
curl -X POST http://127.0.0.1:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"password123"}'
```

### **2. ورود و دریافت توکن**
```bash
curl -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"usernameOrEmail":"testuser","password":"password123"}'
```

### **3. تست میانافزار JWT**
```bash
# جایگزین TOKEN با توکن دریافتی
curl http://127.0.0.1:5000/api/profile \
  -H "Authorization: Bearer TOKEN"
```

### **4. ایجاد تسک**
```bash
curl -X POST http://127.0.0.1:5000/api/tasks \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"تسک تست","priority":3}'
```

---

## ⚠️ **مشکلات احتمالی**

### **خطای "No such file or directory"**
```bash
# مشکل: در مسیر اشتباه هستید
# راه حل: به مسیر درست بروید
cd D:\fanavar\fanavar
ls  # باید app.py را ببینید
```

### **خطای "Module not found"**
```bash
# مشکل: محیط مجازی فعال نیست
# راه حل: محیط مجازی را فعال کنید
.venv\Scripts\Activate.ps1  # Windows PowerShell
```

### **خطای "Port already in use"**
```bash
# مشکل: پورت 5000 در حال استفاده است
# راه حل: برنامه‌های دیگر را ببندید یا پورت را تغییر دهید
# در app.py: app.run(debug=True, port=5001)
```

### **خطای "Permission denied"**
```bash
# مشکل: دسترسی به پوشه‌ها
# راه حل: PowerShell را به عنوان Administrator اجرا کنید
```

### **خطای "Virtual environment not found"**
```bash
# مشکل: محیط مجازی ایجاد نشده
# راه حل: دوباره ایجاد کنید
py -3 -m venv .venv
```

---

## 🔧 **تنظیمات پیشرفته**

### **تغییر پورت**
```python
# در app.py
if __name__ == '__main__':
    app.run(debug=True, port=8000, host='0.0.0.0')
```

### **استفاده از دیتابیس PostgreSQL**
```bash
# نصب psycopg2
pip install psycopg2-binary

# تنظیم متغیر محیطی
export DATABASE_URL="postgresql://user:password@localhost/dbname"
```

### **تنظیمات JWT**
```python
# در app.py
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)
```

---

## 📞 **پشتیبانی**

### **مشکلات رایج**
1. **بررسی نسخه Python**: `python --version`
2. **بررسی فعال بودن محیط مجازی**: `(.venv)` در ابتدای خط
3. **بررسی نصب وابستگی‌ها**: `pip list`
4. **بررسی اجرای سرور**: `netstat -an | findstr :5000`

### **لاگ‌ها**
- **Flask logs**: در ترمینال اجرا
- **Database logs**: در فایل `instance/site.db`
- **Error logs**: در ترمینال و console مرورگر

---

## 🎯 **نتیجه**

پس از اجرای موفق:
- ✅ **سرور Flask**: در حال اجرا روی پورت 5000
- ✅ **دیتابیس SQLite**: ایجاد شده و آماده
- ✅ **API RESTful**: با احراز هویت JWT
- ✅ **ORM پیشرفته**: با SQLAlchemy
- ✅ **میانافزار**: برای اعتبارسنجی خودکار

**دسترسی:**
- 🌐 **وب‌سایت**: http://127.0.0.1:5000
- 🔌 **API**: http://127.0.0.1:5000/api/
- 📚 **مستندات**: این فایل README.md

---

*توسعه داده شده با ❤️ توسط شرکت فناور سلامت ایساتیس*
