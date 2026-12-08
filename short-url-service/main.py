from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime
import os
import secrets
import string

# Подключение к SQLite
os.makedirs("data", exist_ok=True)

DATABASE_URL = "sqlite:///./data/short_urls.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Модель короткой ссылки
class ShortURL(Base):
    __tablename__ = "short_urls"

    id = Column(Integer, primary_key=True, index=True)
    original_url = Column(String, nullable=False)
    short_code = Column(String, unique=True, index=True, nullable=False)
    clicks = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


# Создание таблиц
Base.metadata.create_all(bind=engine)


# Схемы данных API
class URLCreate(BaseModel):
    original_url: HttpUrl


# Инициализация FastAPI
app = FastAPI(title="Short URL Microservice")


# Получение сессии базы данных
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Генерация короткого кода
def generate_short_code(length: int = 6):
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))
# Создать короткую ссылку
@app.post("/shorten", status_code=201)
def create_short_url(url_data: URLCreate, db: Session = Depends(get_db)):
    short_code = generate_short_code()

    while db.query(ShortURL).filter(
        ShortURL.short_code == short_code
    ).first():
        short_code = generate_short_code()

    new_url = ShortURL(
        original_url=str(url_data.original_url),
        short_code=short_code
    )

    db.add(new_url)
    db.commit()
    db.refresh(new_url)

    return {
        "id": new_url.id,
        "original_url": new_url.original_url,
        "short_url": f"http://127.0.0.1:8001/{new_url.short_code}",
        "short_code": new_url.short_code,
        "clicks": new_url.clicks,
        "created_at": new_url.created_at
    }


# Получить все короткие ссылки
@app.get("/urls")
def get_urls(db: Session = Depends(get_db)):
    return db.query(ShortURL).all()


# Получить статистику переходов
@app.get("/stats/{short_code}")
def get_url_stats(short_code: str, db: Session = Depends(get_db)):
    url = db.query(ShortURL).filter(
        ShortURL.short_code == short_code
    ).first()

    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    return {
        "original_url": url.original_url,
        "short_code": url.short_code,
        "clicks": url.clicks,
        "created_at": url.created_at
    }


# Удалить короткую ссылку
@app.delete("/urls/{short_code}")
def delete_short_url(short_code: str, db: Session = Depends(get_db)):
    url = db.query(ShortURL).filter(
        ShortURL.short_code == short_code
    ).first()

    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    db.delete(url)
    db.commit()

    return {"message": "Short URL deleted successfully"}


# Перейти по короткой ссылке
@app.get("/{short_code}")
def redirect_to_original(short_code: str, db: Session = Depends(get_db)):
    url = db.query(ShortURL).filter(
        ShortURL.short_code == short_code
    ).first()

    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    url.clicks += 1
    db.commit()

    return RedirectResponse(url=url.original_url, status_code=302)