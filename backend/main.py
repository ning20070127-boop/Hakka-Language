import json, os, random
from datetime import date
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import Base, engine, SessionLocal
from models import Lesson, QuizQuestion, Progress, FamilyCard
from schemas import QuizSubmit, TrackProgress, CardCreate, RoleplayRequest
from seed_data import seed, DIALECTS

Base.metadata.create_all(bind=engine)
app = FastAPI(title="HakkaDesk 客語五分鐘", version="1.0.0")
origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
frontend = os.getenv("FRONTEND_URL", "").strip()
if frontend:
    origins += [frontend if frontend.startswith("http") else "https://" + frontend]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_origin_regex=r"https://.*\.onrender\.com", allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def get_db():
    db = SessionLocal()
    try:
        seed(db)
        yield db
    finally: db.close()

def progress_row(db):
    today = date.today().isoformat()
    row = db.scalar(select(Progress).where(Progress.date == today))
    if row is None:
        row = Progress(date=today, seconds=0, listening=42, speaking=24, streak=6)
        db.add(row); db.commit(); db.refresh(row)
    return row

@app.get("/api/health")
def health(): return {"status":"ok"}

@app.get("/api/lessons")
def lessons(dialect: str = "sixian", category: str | None = None, db: Session = Depends(get_db)):
    if dialect not in DIALECTS: raise HTTPException(400, "未知腔調")
    query = select(Lesson).where(Lesson.dialect == dialect)
    if category and category != "全部": query = query.where(Lesson.category == category)
    return [{"id":x.id,"title":x.title,"category":x.category,"dialect":x.dialect,"hanzi":x.hanzi,"pinyin":x.pinyin,"mandarin":x.mandarin,"culture":x.culture,"duration":x.duration} for x in db.scalars(query).all()]

@app.get("/api/quiz")
def quiz(dialect: str = "sixian", limit: int = 5, db: Session = Depends(get_db)):
    if dialect not in DIALECTS: raise HTTPException(400, "未知腔調")
    rows = list(db.scalars(select(QuizQuestion).where(QuizQuestion.dialect == dialect)).all())
    random.shuffle(rows)
    return [{"id":q.id,"dialect":q.dialect,"prompt":q.prompt,"audio_text":q.audio_text,"options":q.options.split("|"),"answer":q.answer,"explanation":q.explanation} for q in rows[:max(1,min(limit,20))]]

@app.post("/api/quiz/submit")
def submit(payload: QuizSubmit, db: Session = Depends(get_db)):
    rows = {q.id:q for q in db.scalars(select(QuizQuestion).where(QuizQuestion.id.in_(payload.question_ids))).all()}
    if len(payload.answers) != len(payload.question_ids): raise HTTPException(400, "答案數量不符")
    details=[]
    for qid, ans in zip(payload.question_ids, payload.answers):
        q=rows.get(qid)
        if q: details.append({"question_id":qid,"correct":ans == q.answer,"answer":q.answer,"explanation":q.explanation,"prompt":q.prompt})
    if not details: raise HTTPException(400,"沒有有效題目")
    row=progress_row(db); correct=sum(d["correct"] for d in details)
    row.listening=min(100,row.listening+correct*2); row.speaking=min(100,row.speaking+1); row.seconds=min(300,row.seconds+payload.elapsed_seconds); db.commit()
    return {"score":round(correct/len(details)*100),"correct":correct,"total":len(details),"details":details,"progress":{"listening":row.listening,"speaking":row.speaking,"seconds":row.seconds}}

@app.get("/api/progress")
def get_progress(db: Session=Depends(get_db)):
    p=progress_row(db)
    return {"date":p.date,"seconds":p.seconds,"goal_seconds":300,"listening":p.listening,"speaking":p.speaking,"streak":p.streak,"cards":[{"id":c.id,"hanzi":c.hanzi,"pinyin":c.pinyin,"mandarin":c.mandarin,"dialect":c.dialect} for c in db.scalars(select(FamilyCard)).all()]}

@app.post("/api/progress/track")
def track(payload: TrackProgress, db: Session=Depends(get_db)):
    p=progress_row(db); p.seconds=min(300,p.seconds+payload.seconds); db.commit()
    return {"seconds":p.seconds,"goal_seconds":300}

@app.post("/api/cards")
def add_card(payload: CardCreate, db: Session=Depends(get_db)):
    card=FamilyCard(**payload.model_dump()); db.add(card); db.commit(); db.refresh(card)
    return {"id":card.id,"hanzi":card.hanzi,"pinyin":card.pinyin,"mandarin":card.mandarin,"dialect":card.dialect}

@app.delete("/api/cards/{card_id}")
def delete_card(card_id:int, db:Session=Depends(get_db)):
    c=db.get(FamilyCard,card_id)
    if not c: raise HTTPException(404,"找不到卡片")
    db.delete(c); db.commit(); return {"deleted":True}

TEMPLATES = {
 "sixian":("阿姆，我今晡日會較晝轉屋下。", "aˊ meˊ, ngaiˇ gimˊ budˋ ngidˋ voiˊ kaˋ zuˋ zon doˋ vugˋ haˊ.", "好啊，路項慢慢仔行，𠊎等你轉來食飯。", "hoˋ aˊ, luˊ hongˊ manˊ manˊ eˋ hangˇ, ngaiˇ denˋ ngiˇ zon loiˇ siidˋ pon.", "好，路上慢慢走，我等你回來吃飯。"),
 "hailu":("阿姆，𠊎今晡日會較晝轉屋下。", "aˊ meˋ, ngaiˇ gimˋ buˋ ngidˋ voiˋ kaˇ ziuˇ zonˇ vugˋ haˇ.", "好，路項細義行，𠊎等你轉來食飯。", "hoˋ, luˇ hongˋ seˇ ngiˇ hangˋ, ngaiˇ denˋ ngiˇ zonˇ loiˇ shidˋ pon.", "好，路上小心走，我等你回來吃飯。"),
 "dapu":("阿姆，𠊎今晡日愛較晝正轉屋下。", "aˊ meˊ, ngaiˇ gimˊ buˊ ngidˊ oiˋ kaˊ zhiangˋ zhangˋ zonˋ vugˋ haˋ.", "好，慢慢行，轉來共下食飯。", "hoˋ, manˋ manˋ hangˋ, zonˋ loiˋ kiungˋ haˋ shidˋ pon.", "好，慢慢走，回來一起吃飯。"),
 "sihai":("阿姆，我今晡日加班會較晏轉屋下。", "aˊ meˊ, ngaiˇ gimˊ buˊ ngidˊ gaˊ banˊ voiˊ kaˋ anˋ zonˋ vugˋ haˋ.", "好啊，記得食點東西，路上注意安全。", "hoˋ aˊ, giˋ dedˋ shidˋ diamˋ dungˊ xiˊ, luˋ hongˋ zhuˋ yiˋ onˊ quonˊ.", "好，記得吃點東西，路上注意安全。") }

@app.post("/api/roleplay")
def roleplay(payload: RoleplayRequest):
    if payload.dialect not in DIALECTS: raise HTTPException(400,"未知腔調")
    polished,pinyin,reply,reply_py,zh= TEMPLATES[payload.dialect]
    if payload.scenario == "bedtime":
        polished,pinyin = "𠊎兜共下來唱歌。", "ngaiˇ deuˊ kiung ha loiˇ chong goˊ."
        reply,reply_py,zh = "月光光，秀才郎，𠊎兜共下來唱。", "ngiedˋ gongˊ gongˊ, siu caiˇ longˇ, ngaiˇ deuˊ kiung ha loiˇ chong.", "月亮亮亮，秀才郎，我們一起來唱。"
    elif payload.scenario == "restaurant":
        polished,pinyin = "請問有麼个好食个客家菜？", "qiangˋ munˇ iuˊ maˇ gaiˋ hoˋ siidˋ gaiˋ hakˋ gaˊ coiˋ?"
        reply,reply_py,zh = "招牌薑絲大腸當多人點，還有客家小炒。", "zhauˊ paiˊ giongˊ siiˊ taiˊ chongˇ dongˊ doˊ nginˇ diamˋ, hanˇ iuˊ hakˋ gaˊ seuˋ cauˋ.", "招牌薑絲大腸很多人點，也有客家小炒。"
    elif payload.scenario != "parents":
        polished,pinyin = "𠊎想愛練習講客語。", "ngaiˇ siongˋ oiˋ lienˋ siˋ gongˋ hakˋ ngiˇ."
    answer={"encouragement":"你已經把時間、人物和心意表達出來了，很棒！試著把這句換成更自然的客語：", "polished_hakka_hanzi":polished,"polished_hakka_pinyin":pinyin,"ai_reply_hanzi":reply,"ai_reply_pinyin":reply_py,"ai_reply_mandarin":zh}
    key=os.getenv("OPENAI_API_KEY")
    if key:
        try:
            from openai import OpenAI
            client=OpenAI(api_key=key)
            response=client.chat.completions.create(model="gpt-4o-mini",temperature=0.4,response_format={"type":"json_object"},messages=[{"role":"system","content":"你是友善的台灣客語老師。用繁體中文正向鼓勵，依 dialect 提供客語漢字、拼音和對話回覆。只回 JSON，欄位 encouragement, polished_hakka_hanzi, polished_hakka_pinyin, ai_reply_hanzi, ai_reply_pinyin, ai_reply_mandarin。勿宣稱不確定用語為標準認證答案。"},{"role":"user","content":json.dumps(payload.model_dump(),ensure_ascii=False)}])
            answer.update(json.loads(response.choices[0].message.content or "{}"))
        except Exception: pass
    return answer

