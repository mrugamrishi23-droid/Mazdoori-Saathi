from sqlalchemy.orm import Session
from datetime import date
from .models import WageRecord

def summarize(records):
    work=[r for r in records if r.entry_type=="work"]
    advances=sum(r.amount for r in records if r.entry_type=="advance")
    payments=sum(r.amount for r in records if r.entry_type=="payment")
    earnings=sum(r.amount for r in work)
    return {"total_earnings":earnings,"advances":advances,"payments_received":payments,
            "pending_balance":earnings-advances-payments,
            "working_days":len({r.work_date for r in work}),
            "total_hours":sum(r.hours or 0 for r in work)}

def get_summary(db: Session, start=None, end=None):
    q=db.query(WageRecord)
    if start: q=q.filter(WageRecord.work_date>=start)
    if end: q=q.filter(WageRecord.work_date<=end)
    return summarize(q.all())
