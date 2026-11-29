from app.voice_parser import parse_voice_input

def test_english_work():
    x=parse_voice_input("I worked 8 hours at 600 rupees per day")
    assert (x["entry_type"],x["hours"],x["daily_rate"],x["amount"])==("work",8,600,600)

def test_telugu_english_mixed_work():
    x=parse_voice_input("Nenu today 8 hours work chesanu daily 600 rupees","te-IN")
    assert x["amount"]==600 and x["entry_type"]=="work"

def test_hindi_work():
    x=parse_voice_input("मैंने आज 8 घंटे काम किया 600 रुपये रोज","hi-IN")
    assert x["amount"]==600 and x["hours"]==8

def test_advance():
    x=parse_voice_input("I received 1000 rupees advance")
    assert x["entry_type"]=="advance" and x["amount"]==1000

def test_payment_telugu():
    x=parse_voice_input("నాకు 500 రూపాయలు చెల్లింపు వచ్చింది","te-IN")
    assert x["entry_type"]=="payment" and x["amount"]==500
