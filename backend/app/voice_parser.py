import re
from datetime import date, timedelta
from typing import Optional

DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
def parse_voice_input(text: str, language: str = "en-IN"):
    original = text.strip()
    if not original:
        raise ValueError("Please speak or type your work details.")
    s = original.lower().translate(DIGITS)
    # Queries are handled by the frontend/API summary endpoint, not parsed as transactions.
    advance = any(w in s for w in ["advance", "అడ్వాన్స్", "ముందస్తు", "अग्रिम", "पेशगी"])
    payment = any(w in s for w in ["received", "payment", "paid", "చెల్లింపు", "అందుకున్న", "డబ్బులు వచ్చాయి", "జమ", "मिला", "मिले", "भुगतान", "पैसे मिले"])
    kind = "advance" if advance else ("payment" if payment else "work")
    nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", s)]
    if not nums:
        raise ValueError("Could not identify a number. Please say the amount using digits, for example 600 rupees.")
    if kind in ("advance", "payment"):
        amount = int(nums[-1])
        if amount <= 0: raise ValueError("Amount must be greater than zero.")
        return dict(entry_type=kind, work_date=date.today().isoformat(), hours=0, daily_rate=0, amount=amount, note=original, confidence="medium")
    hm = re.search(r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|గంటలు|గంట|घंटे|घंटा)", s)
    hours = float(hm.group(1)) if hm else 8.0
    if not 0 < hours <= 24: raise ValueError("Working hours must be between 0 and 24.")
    # Daily wage marker can appear before or after the number.
    rate_patterns = [
        r"(?:daily|per day|రోజుకు|రోజు|प्रति दिन|रोज़|रोज)\s*(?:₹|rs\.?|rupees?)?\s*(\d[\d,]*)",
        r"(\d[\d,]*)\s*(?:rupees?|rs\.?|₹)?\s*(?:per day|a day|daily|రోజుకు|రోజు|प्रति दिन|रोज़|रोज)"
    ]
    rate = None
    for pat in rate_patterns:
        m = re.search(pat, s)
        if m: rate = int(m.group(1).replace(",", "")); break
    if rate is None:
        currency = re.search(r"(?:₹|rs\.?|rupees?|రూపాయలు|రూపాయల|रुपये|रुपए)\s*(\d[\d,]*)|(\d[\d,]*)\s*(?:rupees?|rs\.?|₹|రూపాయలు|రూపాయల|रुपये|रुपए)", s)
        if currency: rate = int((currency.group(1) or currency.group(2)).replace(",", ""))
    if rate is None:
        candidates = [int(n) for n in nums if n != hours]
        if candidates: rate = candidates[-1]
    if not rate or rate <= 0: raise ValueError("Please tell me your daily wage, for example 600 rupees per day.")
    amount = round(rate * hours / 8)
    return dict(entry_type="work", work_date=date.today().isoformat(), hours=hours, daily_rate=rate, amount=amount, note=original, confidence="medium")
