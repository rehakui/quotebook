from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel

from .database import Base, engine, SessionLocal
from .models import Quote

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class QuoteCreate(BaseModel):
    text: str
    author: str

@app.get("/")
def root():
    return {"message": "QuoteBook is running"}

@app.get("/quotes")
def list_quotes(db: Session = Depends(get_db)):
    quotes = db.execute(select(Quote)).scalars().all()
    return [
        {
            "id": q.id,
            "text": q.text,
            "author": q.author
        }
        for q in quotes
    ]

@app.post("/quotes")
def create_quote(payload: QuoteCreate, db: Session = Depends(get_db)):
    quote = Quote(text=payload.text, author=payload.author)
    db.add(quote)
    db.commit()
    db.refresh(quote)

    return {
        "id": quote.id,
        "text": quote.text,
        "author": quote.author
    }