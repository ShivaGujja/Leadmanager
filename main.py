from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from pymongo import MongoClient
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os
import uuid
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# MongoDB
client = MongoClient(os.getenv("MONGODB_URI"))
db = client["leadmanager"]
leads_col = db["leads"]
emails_col = db["emails"]

# Config
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
REDIRECT_URL = os.getenv("REDIRECT_URL", "https://admexo.in")

# ── Models ──────────────────────────────────────────────
class Lead(BaseModel):
    name: str
    email: str
    phone: str
    company: str = ""
    requirement: str

# ── Pages ───────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def form_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    total_leads = leads_col.count_documents({})
    total_sent = emails_col.count_documents({})
    total_opened = emails_col.count_documents({"opened": True})
    total_clicked = emails_col.count_documents({"clicked": True})
    open_rate = round((total_opened / total_sent * 100), 1) if total_sent else 0
    click_rate = round((total_clicked / total_sent * 100), 1) if total_sent else 0
    leads = list(leads_col.find({}, {"_id": 0}).sort("submitted_at", -1).limit(20))

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_leads": total_leads,
        "total_sent": total_sent,
        "total_opened": total_opened,
        "total_clicked": total_clicked,
        "open_rate": open_rate,
        "click_rate": click_rate,
        "leads": leads,
    })

# ── Submit Lead ─────────────────────────────────────────
@app.post("/submit")
async def submit_lead(lead: Lead, background_tasks: BackgroundTasks):
    tracking_id = str(uuid.uuid4())
    lead_data = lead.dict()
    lead_data["submitted_at"] = datetime.utcnow().isoformat()
    lead_data["tracking_id"] = tracking_id
    leads_col.insert_one(lead_data)

    emails_col.insert_one({
        "tracking_id": tracking_id,
        "email": lead.email,
        "name": lead.name,
        "sent_at": datetime.utcnow().isoformat(),
        "opened": False,
        "clicked": False,
    })

    background_tasks.add_task(send_email, lead, tracking_id)
    return {"status": "success", "message": "Lead captured and email sent!"}

# ── Email Sending ────────────────────────────────────────
def send_email(lead: Lead, tracking_id: str):
    try:
        pixel_url = f"{BASE_URL}/track/open/{tracking_id}"
        click_url = f"{BASE_URL}/track/click/{tracking_id}"

        html_body = f"""
        <html><body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2>Hi {lead.name},</h2>
            <p>Thank you for reaching out to us!</p>
            <p>We received your requirement: <strong>"{lead.requirement}"</strong></p>
            <p>Our team will get back to you shortly.</p>
            <br>
            <a href="{click_url}" style="background:#4F46E5;color:white;padding:12px 24px;
               border-radius:6px;text-decoration:none;font-weight:bold;">
               Learn More About Us
            </a>
            <br><br>
            <p>Regards,<br><strong>Team ADMEXO</strong></p>
            <img src="{pixel_url}" width="1" height="1" style="display:none;" />
        </body></html>
        """

        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Thanks for reaching out, {lead.name}!"
        msg["From"] = GMAIL_USER
        msg["To"] = lead.email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_USER, lead.email, msg.as_string())
    except Exception as e:
        print(f"Email error: {e}")

# ── Tracking ─────────────────────────────────────────────
@app.get("/track/open/{tracking_id}")
async def track_open(tracking_id: str):
    emails_col.update_one(
        {"tracking_id": tracking_id},
        {"$set": {"opened": True, "opened_at": datetime.utcnow().isoformat()}}
    )
    # Return 1x1 transparent pixel
    pixel = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x00\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
    return Response(content=pixel, media_type="image/gif")

@app.get("/track/click/{tracking_id}")
async def track_click(tracking_id: str):
    emails_col.update_one(
        {"tracking_id": tracking_id},
        {"$set": {"clicked": True, "clicked_at": datetime.utcnow().isoformat()}}
    )
    return RedirectResponse(url=REDIRECT_URL)

# ── AI Lead Classification (Bonus) ───────────────────────
@app.get("/api/classify/{tracking_id}")
async def classify_lead(tracking_id: str):
    lead = leads_col.find_one({"tracking_id": tracking_id}, {"_id": 0})
    if not lead:
        return {"error": "Lead not found"}
    req = lead.get("requirement", "").lower()
    if any(w in req for w in ["chatbot", "ai", "automation", "ml", "model"]):
        category, priority = "AI Automation", "High"
    elif any(w in req for w in ["website", "web", "app", "mobile"]):
        category, priority = "Web/App Development", "Medium"
    elif any(w in req for w in ["data", "analytics", "dashboard", "report"]):
        category, priority = "Data & Analytics", "Medium"
    else:
        category, priority = "General Inquiry", "Low"
    leads_col.update_one({"tracking_id": tracking_id}, {"$set": {"category": category, "priority": priority}})
    return {"category": category, "priority": priority}
