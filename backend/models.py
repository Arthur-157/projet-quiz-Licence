from sqlalchemy import Column, Integer, String, Text, JSON, ForeignKey, Boolean, DateTime, func
from database import Base

class Cours(Base):
    __tablename__ = "cours"
    id = Column(Integer, primary_key=True, index=True)
    titre = Column(String(255))
    date_upload = Column(DateTime(timezone=True), server_default=func.now())
    niveau = Column(String(50))

class Chunk(Base):
    __tablename__ = "chunks"
    id = Column(Integer, primary_key=True)
    cours_id = Column(Integer, ForeignKey("cours.id"))
    titre_api = Column(String(255)) # Ex: "Thèse et antithèse" - généré par API
    contenu = Column(Text)

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True)
    chunk_id = Column(Integer, ForeignKey("chunks.id"))
    niveau = Column(String(50)) # facile, moyen, difficile
    bloom = Column(String(50))
    question = Column(Text)
    options = Column(JSON)
    reponse = Column(String(10))
    explication = Column(Text)

class Tentative(Base):
    __tablename__ = "tentatives"
    id = Column(Integer, primary_key=True)
    question_id = Column(Integer, ForeignKey("questions.id"))
    est_correct = Column(Boolean)
    date = Column(DateTime(timezone=True), server_default=func.now())