# Lead Management & Email Tracking System

A lightweight CRM tool built for small businesses and freelancers to capture leads, send automated follow-up emails, and track engagement — all from a single self-hosted dashboard.

## What It Does

When a potential customer fills out your lead capture form, the system:

1. **Captures the lead** — stores their name, email, phone, company, and requirement in MongoDB.
2. **Sends an automated email** — a branded HTML follow-up email is dispatched instantly via Gmail SMTP.
3. **Tracks engagement** — a hidden tracking pixel detects when the email is opened, and a redirect link tracks when the recipient clicks through.
4. **Displays analytics** — a real-time dashboard shows total leads, emails sent, open rates, click rates, and a table of recent submissions.
5. **Classifies leads** — a built-in rule engine categorises each lead (AI Automation, Web/App Development, Data & Analytics, or General Inquiry) and assigns a priority level.

## Who It's For

- **Freelancers** who want to automate lead follow-ups without paying for a full CRM.
- **Small agencies** that need a quick way to capture and qualify inbound leads.
- **Side-project builders** who want email tracking without third-party dependencies.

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
- `GET /` → Lead capture form
- `POST /submit` → Submit lead + send email
- `GET /dashboard` → Analytics dashboard
- `GET /track/open/{id}` → Email open pixel
- `GET /track/click/{id}` → Link click tracker + redirect
- `GET /api/classify/{id}` → AI lead classification

## Setup Instructions

### 1. MongoDB Atlas
1. Go to https://mongodb.com/atlas → Create free account
2. Create a free cluster (M0)
3. Database Access → Add user → username + password
4. Network Access → Add IP → Allow from anywhere (0.0.0.0/0)
5. Connect → Drivers → Copy connection string
6. Replace `<password>` with your password in the string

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
