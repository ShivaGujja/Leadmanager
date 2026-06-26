# Lead Management & Email Tracking System

## Setup Instructions

### 1. MongoDB Atlas
1. Go to https://mongodb.com/atlas → Create free account
2. Create a free cluster (M0)
3. Database Access → Add user → username + password
4. Network Access → Add IP → Allow from anywhere (0.0.0.0/0)
5. Connect → Drivers → Copy connection string
6. Replace <password> with your password in the string

### 2. Gmail App Password
1. Go to myaccount.google.com → Security
2. Enable 2-Step Verification if not done
3. Search "App Passwords" → Select Mail → Generate
4. Copy the 16-character password

### 3. Local Setup
```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in your values in .env
uvicorn main:app --reload
```
Visit: http://localhost:8000
Dashboard: http://localhost:8000/dashboard

### 4. Deploy to Render.com
1. Push this folder to a GitHub repo
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Add environment variables from .env
5. Deploy → get your live URL
6. Update BASE_URL env var to your Render URL

## Architecture
- **Frontend**: HTML form → POST /submit
- **Backend**: FastAPI (Python)
- **Database**: MongoDB Atlas (leads + email tracking)
- **Email**: Gmail SMTP with HTML template
- **Open Tracking**: 1x1 pixel GIF served at /track/open/{id}
- **Click Tracking**: Redirect endpoint at /track/click/{id}
- **Dashboard**: /dashboard shows all stats + leads table
- **AI Bonus**: /api/classify/{tracking_id} classifies leads by category + priority

## API Endpoints
- GET / → Lead capture form
- POST /submit → Submit lead + send email
- GET /dashboard → Analytics dashboard
- GET /track/open/{id} → Email open pixel
- GET /track/click/{id} → Link click tracker + redirect
- GET /api/classify/{id} → AI lead classification
