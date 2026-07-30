import json, time, os
from fastapi import FastAPI, Depends, UploadFile, Form
from sqlalchemy.orm import Session
import google.generativeai as genai
from database import engine, get_db, Base
import models

# Init
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
modele = genai.GenerativeModel('gemini-1.5-flash')
Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- TES 2 FONCTIONS QU'ON A VALIDÉES ---

def decoupage_semantique_llm(texte: str):
    prompt = f"""Découpe en 3-6 blocs thématiques. Format JSON: [{{"titre": "...", "contenu": "..."}}]. Cours: {texte[:8000]}"""
    resp = modele.generate_content(prompt)
    clean = resp.text.replace("```json","").replace("```","").strip()
    return json.loads(clean)

def generer_3_niveaux_bloom(titre, contenu):
    prompt = f"""Titre:{titre} Contenu:{contenu[:2500]} Génère 3 QCM JSON (facile Se souvenir, moyen Appliquer, difficile Analyser). Format: [{{"niveau":"facile","bloom":"...","question":"...","options":{{"A":"..","B":"..","C":"..","D":".."}},"reponse":"A","explication":"..."}}]"""
    resp = modele.generate_content(prompt)
    clean = resp.text.replace("```json","").replace("```","").strip()
    return json.loads(clean)

# --- LES ROUTES QUE NEXT.JS VA APPELER ---

@app.post("/api/cours/upload")
def upload_cours(file: UploadFile, db: Session = Depends(get_db)):
    texte = file.file.read().decode('utf-8')
    
    # 1. Crée le cours
    nouveau_cours = models.Cours(titre=file.filename)
    db.add(nouveau_cours)
    db.commit()
    
    # 2. Découpage sémantique (1 appel API)
    chunks_qualite = decoupage_semantique_llm(texte)
    
    for c in chunks_qualite:
        new_chunk = models.Chunk(cours_id=nouveau_cours.id, titre_api=c['titre'], contenu=c['contenu'])
        db.add(new_chunk)
        db.commit()
        
        # 3. Génération Bloom (1 appel par chunk)
        questions = generer_3_niveaux_bloom(c['titre'], c['contenu'])
        for q in questions:
            new_q = models.Question(chunk_id=new_chunk.id, **q)
            db.add(new_q)
        db.commit()
        time.sleep(13) # respect quota
        
    return {"message": "Cours sauvegardé en MySQL", "cours_id": nouveau_cours.id}

@app.get("/api/cours")
def list_cours(db: Session = Depends(get_db)):
    return db.query(models.Cours).all()

@app.get("/api/cours/{cours_id}/questions")
def get_questions(cours_id: int, db: Session = Depends(get_db)):
    # Récupère toutes les questions d'un cours pour le graphe
    return db.query(models.Question).join(models.Chunk).filter(models.Chunk.cours_id == cours_id).all()

@app.post("/api/quiz/next")
def next_question(historique: dict, cours_id: int, db: Session = Depends(get_db)):
    # historique = {"bonnes": 2, "total": 3}
    taux = historique['bonnes']/historique['total'] if historique['total']>0 else 0
    niveau_cible = "facile" if taux<0.4 else "moyen" if taux<0.75 else "difficile"
    
    q = db.query(models.Question).join(models.Chunk).filter(models.Chunk.cours_id==cours_id, models.Question.niveau==niveau_cible).first()
    return q


@app.post("/api/cours/upload")
def upload_cours(
    file: UploadFile,
    niveau: str = Form(...), # <- On récupère "3ème" depuis Next.js
    db: Session = Depends(get_db)
):
    texte = file.file.read().decode('utf-8', errors='ignore')

    nouveau_cours = models.Cours(titre=file.filename, niveau=niveau)
    db.add(nouveau_cours)
    db.commit()

    # Ton découpage validé
    chunks_qualite = decoupage_semantique_llm(texte)

    for c in chunks_qualite:
        new_chunk = models.Chunk(cours_id=nouveau_cours.id, titre_api=c['titre'], contenu=c['contenu'])
        db.add(new_chunk)
        db.commit()

        # Ici le niveau sert à adapter la difficulté des questions
        questions = generer_3_niveaux_bloom(c['titre'], c['contenu'], classe=niveau)
        for q in questions:
            # on ajoute q['options'] doit être un dict
            db.add(models.Question(chunk_id=new_chunk.id, **q))
        db.commit()
        time.sleep(13)

    return {"cours_id": nouveau_cours.id, "nb_chunks": len(chunks_qualite)}