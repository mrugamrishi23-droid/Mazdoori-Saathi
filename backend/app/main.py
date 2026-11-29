import os, json, urllib.request
from datetime import date, timedelta
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from .database import Base, engine, get_db
from .models import WageRecord
from .voice_parser import parse_voice_input
from .wage_calculator import get_summary

Base.metadata.create_all(bind=engine)
app=FastAPI(title="Mazdoori Saathi API",version="2.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=False,allow_methods=["*"],allow_headers=["*"])

class VoiceRequest(BaseModel):
    text:str=Field(min_length=1,max_length=1000)
    language:str="en-IN"
class RecordRequest(BaseModel):
    entry_type:str
    work_date:date
    hours:float=0
    daily_rate:int=0
    amount:int=Field(gt=0)
    note:str=""
class AIRequest(BaseModel):
    text:str
    language:str="en-IN"

def record_dict(r):
    return {"id":r.id,"entry_type":r.entry_type,"work_date":r.work_date.isoformat(),"hours":r.hours or 0,"daily_rate":r.daily_rate or 0,"amount":r.amount,"note":r.note or ""}

@app.get("/")
def home(): return {"message":"Welcome to Mazdoori Saathi API","status":"running"}
@app.get("/api/health")
def health(): return {"status":"healthy","llm_configured":bool(os.getenv("LLM_API_KEY"))}

@app.post("/api/parse")
def parse_input(req:VoiceRequest):
    try:
        return parse_voice_input(req.text,req.language)
    except ValueError as e: raise HTTPException(400,detail=str(e))

@app.post("/api/ai/understand")
def ai_understand(req:AIRequest):
    key=os.getenv("LLM_API_KEY")
    if not key: return {"mode":"local","result":parse_voice_input(req.text,req.language)}
    # Optional OpenAI-compatible endpoint; local parsing remains the no-key fallback.
    try:
        url=os.getenv("LLM_BASE_URL","https://api.openai.com/v1")
        model=os.getenv("LLM_MODEL","gpt-4o-mini")
        payload={"model":model,"temperature":0,"response_format":{"type":"json_object"},
                 "messages":[{"role":"system","content":"Extract a wage transaction from Telugu, Hindi, English or mixed speech. Return JSON only with entry_type (work|advance|payment), work_date (YYYY-MM-DD), hours, daily_rate, amount, note. Do not invent missing values. For work amount = daily_rate * hours / 8."},{"role":"user","content":req.text}]}
        data=json.dumps(payload).encode()
        request=urllib.request.Request(url.rstrip("/")+"/chat/completions",data=data,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
        with urllib.request.urlopen(request,timeout=12) as response: out=json.loads(response.read())
        result=json.loads(out["choices"][0]["message"]["content"])
        result["confidence"]="llm"
        return {"mode":"llm","result":result}
    except Exception:
        return {"mode":"local_fallback","result":parse_voice_input(req.text,req.language)}

@app.post("/api/records")
def create_record(req:RecordRequest,db:Session=Depends(get_db)):
    if req.entry_type not in ("work","advance","payment"): raise HTTPException(400,"Invalid transaction type")
    if req.entry_type=="work" and (req.hours<=0 or req.hours>24 or req.daily_rate<=0): raise HTTPException(400,"Work entries require valid hours and daily wage")
    r=WageRecord(entry_type=req.entry_type,work_date=req.work_date,hours=req.hours,daily_rate=req.daily_rate,amount=req.amount,note=req.note[:300])
    db.add(r); db.commit(); db.refresh(r)
    return {"message":"Record saved successfully","record":record_dict(r)}
@app.get("/api/records")
def records(start:date|None=None,end:date|None=None,db:Session=Depends(get_db)):
    q=db.query(WageRecord)
    if start:q=q.filter(WageRecord.work_date>=start)
    if end:q=q.filter(WageRecord.work_date<=end)
    return [record_dict(r) for r in q.order_by(WageRecord.work_date.desc(),WageRecord.id.desc()).all()]
@app.get("/api/summary")
def summary(period:str="all",db:Session=Depends(get_db)):
    today=date.today()
    if period=="month": start=today.replace(day=1); end=today
    elif period=="week": start=today-timedelta(days=today.weekday()); end=today
    elif period=="today": start=end=today
    else: start=end=None
    return get_summary(db,start,end)
@app.get("/api/reports/monthly")
def monthly_report(year:int=Query(default=date.today().year,ge=2000,le=2100),db:Session=Depends(get_db)):
    result=[]
    for month in range(1,13):
        start=date(year,month,1)
        end=date(year+1,1,1) if month==12 else date(year,month+1,1)
        from datetime import timedelta
        result.append({"month":month,"summary":get_summary(db,start,end-timedelta(days=1))})
    return {"year":year,"months":result}
