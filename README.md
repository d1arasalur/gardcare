# 🌿 GarCare — Smart Agricultural Management Platform

> *From IT professional to successful farmer — with intelligence.*

GarCare is a full-stack web application built with Django and PostgreSQL that helps IT professionals transition to farming and gardening. It provides an AI-powered assistant (powered by Claude), crop tracking, farm management, task planning, weather logging, and a rich technique library.

---

## ✨ Features

- **🌾 Farm & Crop Management** — Track multiple farms, crops, growth logs, and harvest history
- **🤖 AI Agricultural Assistant** — Ask farming questions in plain English, powered by Anthropic Claude
- **📋 Task Manager** — Kanban-style task board for farm activities
- **📚 Techniques Library** — 12+ pre-seeded farming techniques with step-by-step guides
- **🌤️ Weather Logger** — Track temperature, humidity, rainfall per farm
- **👤 User Profiles** — Role-based experience levels, farm interests
- **🎨 Premium Design** — Organic luxury aesthetic with forest green + golden wheat palette

---

## 🛠️ Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | Django 4.2, Python 3.10+            |
| Database    | PostgreSQL (via psycopg2)           |
| AI          | Anthropic Claude (claude-opus-4-5) |
| Frontend    | HTML5, CSS3, Vanilla JS, Chart.js   |
| Auth        | Django Sessions                     |
| Static      | WhiteNoise                          |
| Fonts       | Playfair Display + DM Sans          |

---

## ⚡ Quick Setup

### 1. Prerequisites

- Python 3.10 or higher
- PostgreSQL 14+ (install pgAdmin 4 for GUI management)
- Git

### 2. Clone & Create Virtual Environment

```bash
# Navigate to your projects folder
cd ~/projects

# Create virtual environment
python -m venv garcare-env

# Activate (macOS/Linux)
source garcare-env/bin/activate

# Activate (Windows)
garcare-env\Scripts\activate

# Install dependencies
cd garcare
pip install -r requirements.txt
```

### 3. PostgreSQL Database Setup (pgAdmin)

1. Open pgAdmin 4
2. Connect to your PostgreSQL server
3. Right-click **Databases** → **Create** → **Database**
4. Name it: `garcare_db`
5. Click **Save**

Or via command line:
```bash
psql -U postgres
CREATE DATABASE garcare_db;
\q
```

### 4. Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env with your values
nano .env   # or open in any text editor
```

Your `.env` file should look like:
```env
SECRET_KEY=your-super-secret-key-here-change-this
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=garcare_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

ANTHROPIC_API_KEY=sk-ant-your-key-here

EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

> 💡 Get your Anthropic API key at [console.anthropic.com](https://console.anthropic.com)

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Create Admin User

```bash
python manage.py createsuperuser
```

### 7. Seed Techniques Library

```bash
python manage.py seed_techniques
```

This adds 12 farming techniques including Raised Bed Gardening, Drip Irrigation, Vermicomposting, IPM, and more.

### 8. Collect Static Files (Production)

```bash
python manage.py collectstatic
```

### 9. Run Development Server

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** — you'll be redirected to the login page.

---

## 🗂️ Project Structure

```
garcare/
├── garcare/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/         # Authentication & user profiles
│   ├── models.py     # UserProfile model
│   ├── views.py      # Login, register, profile
│   └── templates/
├── core/             # Main app
│   ├── models.py     # FarmProfile, Crop, Task, etc.
│   ├── views.py      # All farm/crop/AI views
│   ├── management/
│   │   └── commands/
│   │       └── seed_techniques.py
│   └── templates/
├── static/
│   ├── css/garcare.css   # All styles
│   └── js/garcare.js     # All client JS
├── templates/            # Base templates
├── media/                # User uploads
├── requirements.txt
└── .env.example
```

---

## 🔗 URL Routes

| URL | Description |
|-----|-------------|
| `/` | Redirects to dashboard |
| `/accounts/login/` | Login page |
| `/accounts/register/` | Registration |
| `/accounts/profile/` | User profile |
| `/dashboard/` | Main dashboard |
| `/farms/` | Farm list & creation |
| `/crops/` | All crops |
| `/ai/` | AI assistant chat |
| `/tasks/` | Kanban task board |
| `/techniques/` | Farming techniques library |
| `/weather/` | Weather logging |
| `/admin/` | Django admin |
| `/api/ai-chat/` | AI chat API endpoint |

---

## 🤖 AI Assistant

The AI assistant uses Anthropic's Claude model with a system prompt specialized for:
- IT professionals transitioning to agriculture
- Kerala/tropical climate context
- Organic farming practices
- Beginner-friendly explanations

The user's farm and crop context is automatically included in every query.

---

## 🚀 Production Deployment (Gunicorn + Nginx)

```bash
# Install gunicorn (already in requirements.txt)
pip install gunicorn

# Set production environment
export DEBUG=False
export ALLOWED_HOSTS=yourdomain.com

# Collect static files
python manage.py collectstatic

# Run with Gunicorn
gunicorn garcare.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

**Nginx config snippet:**
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /static/ {
        alias /path/to/garcare/staticfiles/;
    }
    location /media/ {
        alias /path/to/garcare/media/;
    }
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🌱 Getting Started as a New User

1. Register at `/accounts/register/` — choose your background and primary interest
2. Create your first Farm at `/farms/`
3. Add your first Crop to that farm
4. Ask the AI assistant a farming question at `/ai/`
5. Browse the Techniques library for tips at `/techniques/`
6. Log tasks on your Kanban board at `/tasks/`

---

## 📞 Support

Built with ❤️ for IT professionals making the green transition.

For questions about Django: [docs.djangoproject.com](https://docs.djangoproject.com)  
For Anthropic API: [docs.anthropic.com](https://docs.anthropic.com)  
For PostgreSQL: [postgresql.org/docs](https://postgresql.org/docs)
