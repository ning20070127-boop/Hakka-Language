from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class Lesson(Base):
    __tablename__ = "lessons"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(40), index=True)
    dialect: Mapped[str] = mapped_column(String(20), index=True)
    hanzi: Mapped[str] = mapped_column(Text)
    pinyin: Mapped[str] = mapped_column(Text)
    mandarin: Mapped[str] = mapped_column(Text)
    culture: Mapped[str] = mapped_column(Text)
    duration: Mapped[str] = mapped_column(String(20), default="5 分鐘")

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dialect: Mapped[str] = mapped_column(String(20), index=True)
    prompt: Mapped[str] = mapped_column(Text)
    audio_text: Mapped[str] = mapped_column(Text)
    options: Mapped[str] = mapped_column(Text)
    answer: Mapped[int] = mapped_column(Integer)
    explanation: Mapped[str] = mapped_column(Text)

class Progress(Base):
    __tablename__ = "progress"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    seconds: Mapped[int] = mapped_column(Integer, default=0)
    listening: Mapped[int] = mapped_column(Integer, default=42)
    speaking: Mapped[int] = mapped_column(Integer, default=24)
    streak: Mapped[int] = mapped_column(Integer, default=1)

class FamilyCard(Base):
    __tablename__ = "family_cards"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    hanzi: Mapped[str] = mapped_column(Text)
    pinyin: Mapped[str] = mapped_column(Text)
    mandarin: Mapped[str] = mapped_column(Text)
    dialect: Mapped[str] = mapped_column(String(20))

