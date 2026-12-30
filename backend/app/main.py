import csv, io, os
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from dotenv import load_dotenv
from .database import Base, engine, get_db
from .models import Lead
from .schemas import LeadCreate, LeadUpdate, LeadOut

load_dotenv()
Base.metadata.create_all(bind=engine)
app = FastAPI(title="SalesGenie AI API", version="1.0.0",
              description="Sales CRM and lead intelligence API — Developer: Deepika Lakshmi")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"message": "SalesGenie AI API is running", "developer": "Deepika Lakshmi"}

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/leads", response_model=list[LeadOut])
def list_leads(q: Optional[str] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Lead)
    if q:
        term = f"%{q}%"
        query = query.filter(or_(Lead.name.ilike(term), Lead.company.ilike(term), Lead.email.ilike(term)))
    if status and status != "ALL":
        query = query.filter(Lead.status == status)
    return query.order_by(Lead.id.desc()).all()

@app.post("/api/leads", response_model=LeadOut, status_code=201)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    lead = Lead(**payload.model_dump())
    db.add(lead); db.commit(); db.refresh(lead)
    return lead

@app.get("/api/leads/{lead_id}", response_model=LeadOut)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(404, "Lead not found")
    return lead

@app.patch("/api/leads/{lead_id}", response_model=LeadOut)
def update_lead(lead_id: int, payload: LeadUpdate, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(404, "Lead not found")
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(lead, key, value)
    db.commit(); db.refresh(lead)
    return lead

@app.delete("/api/leads/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(404, "Lead not found")
    db.delete(lead); db.commit()
    return {"message": "Lead deleted"}

def score_lead(lead):
    role = 25 if any(x in (lead.role or "").lower() for x in ["chief", "cto", "founder", "director", "manager"]) else 15
    company = 20 if lead.company else 5
    contact = 20 if lead.email and "@" in lead.email else 5
    stage = {"NEW": 5, "CONTACTED": 10, "QUALIFIED": 20, "PROPOSAL": 25, "NEGOTIATION": 25, "CONVERTED": 25}.get(lead.status, 5)
    context = 10 if len(lead.notes or "") > 20 else 5
    total = min(100, role + company + contact + stage + context)
    return {"score": total, "factors": {"role_fit": role, "company_context": company,
            "contactability": contact, "pipeline_stage": stage, "notes_context": context}}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    leads = db.query(Lead).all()
    total = len(leads)
    qualified = sum(1 for x in leads if x.status in ["QUALIFIED", "PROPOSAL", "NEGOTIATION"])
    converted = sum(1 for x in leads if x.status == "CONVERTED")
    value = sum(x.deal_value or 0 for x in leads if x.status != "CONVERTED")
    return {"total_leads": total, "qualified_leads": qualified, "pipeline_value": value,
            "conversion_rate": round(converted / total * 100, 1) if total else 0,
            "status_counts": {s: sum(1 for x in leads if x.status == s) for s in
                              ["NEW", "CONTACTED", "QUALIFIED", "PROPOSAL", "NEGOTIATION", "CONVERTED"]}}

@app.post("/api/leads/{lead_id}/insights")
def insights(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(404, "Lead not found")
    scoring = score_lead(lead)
    prompt = (f"Give concise sales qualification insights for this lead. Be factual and do not invent facts. "
              f"Name: {lead.name}; company: {lead.company}; role: {lead.role}; status: {lead.status}; "
              f"deal value: {lead.deal_value}; notes: {lead.notes}. Score: {scoring['score']}/100.")
    text = None
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            from google import genai
            client = genai.Client(api_key=key)
            response = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"), contents=prompt)
            text = response.text
        except Exception:
            text = None
    if not text:
        text = (f"{lead.name} is currently at the {lead.status} stage with a transparent lead score of "
                f"{scoring['score']}/100. Confirm the prospect's business need, decision timeline, and budget. "
                f"Suggested next step: send a relevant follow-up and offer a short product demonstration.")
    return {"lead_id": lead.id, "score": scoring, "insights": text,
            "ai_mode": "Gemini" if key and text else "Local fallback"}

@app.post("/api/leads/{lead_id}/outreach")
def outreach(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(404, "Lead not found")
    subject = f"Exploring how we can support {lead.company or 'your team'}"
    body = (f"Hi {lead.name},\\n\\nI hope you are doing well. I wanted to follow up and learn more about "
            f"your priorities at {lead.company or 'your organisation'}. Based on our conversation, "
            f"I would be happy to share how our solution may help.\\n\\nWould you be available for a brief "
            f"discussion this week?\\n\\nBest regards,\\nSales Team")
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            from google import genai
            client = genai.Client(api_key=key)
            prompt = f"Draft a concise professional sales email to {lead.name} at {lead.company}. Context: {lead.notes}. Return subject then body."
            response = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"), contents=prompt)
            body = response.text or body
        except Exception: pass
    return {"subject": subject, "body": body}

@app.post("/api/import/csv")
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".csv"): raise HTTPException(400, "Please upload a CSV file")
    raw = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw))
    created = 0
    for row in reader:
        name = (row.get("name") or "").strip()
        if not name: continue
        lead = Lead(name=name, email=row.get("email", ""), company=row.get("company", ""),
                    role=row.get("role", ""), deal_value=float(row.get("deal_value") or 0),
                    status=(row.get("status") or "NEW").upper(), notes=row.get("notes", ""))
        db.add(lead); created += 1
    db.commit()
    return {"imported": created}
