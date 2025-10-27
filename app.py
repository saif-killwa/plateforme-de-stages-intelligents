import streamlit as st
import pandas as pd
from datetime import datetime
import json
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from datasets import load_dataset
import PyPDF2
import io
import re
import torch
import sqlite3
import os

# Configuration de la page
st.set_page_config(page_title="Plateforme de Stages Intelligents", layout="wide")

# ========================================
# BASE DE DONNÉES SQLITE
# ========================================

DB_NAME = "candidats.db"

def init_database():
    """Initialise la base de données SQLite"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Table des candidats
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS candidats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        telephone TEXT,
        poste_recherche TEXT NOT NULL,
        niveau_etude TEXT,
        disponibilite DATE,
        date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        cv_text TEXT,
        score_global INTEGER DEFAULT 0,
        niveau_experience TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Table des compétences
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS competences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidat_id INTEGER,
        competence TEXT,
        FOREIGN KEY (candidat_id) REFERENCES candidats(id) ON DELETE CASCADE
    )
    ''')
    
    # Table des domaines
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS domaines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidat_id INTEGER,
        domaine TEXT,
        score REAL,
        FOREIGN KEY (candidat_id) REFERENCES candidats(id) ON DELETE CASCADE
    )
    ''')
    
    # Table des entités NER
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS entites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidat_id INTEGER,
        texte TEXT,
        type TEXT,
        score REAL,
        FOREIGN KEY (candidat_id) REFERENCES candidats(id) ON DELETE CASCADE
    )
    ''')
    
    # Table des résumés
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidat_id INTEGER UNIQUE,
        resume_text TEXT,
        FOREIGN KEY (candidat_id) REFERENCES candidats(id) ON DELETE CASCADE
    )
    ''')
    
    conn.commit()
    conn.close()

# Fonctions CRUD
def ajouter_candidat(nom, email, telephone, poste, niveau, disponibilite, cv_text, analysis):
    """Ajoute un candidat dans la base de données"""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO candidats (nom, email, telephone, poste_recherche, niveau_etude, 
                              disponibilite, cv_text, score_global, niveau_experience)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (nom, email, telephone, poste, niveau, disponibilite, cv_text,
              analysis.get('score_global', 0), analysis.get('niveau_experience', 'Non déterminé')))
        
        candidat_id = cursor.lastrowid
        
        # Insérer les compétences
        for comp in analysis.get('competences_detectees', []):
            cursor.execute('INSERT INTO competences (candidat_id, competence) VALUES (?, ?)',
                         (candidat_id, comp))
        
        # Insérer les domaines
        for dom in analysis.get('domaines', []):
            cursor.execute('INSERT INTO domaines (candidat_id, domaine, score) VALUES (?, ?, ?)',
                         (candidat_id, dom['domaine'], dom['score']))
        
        # Insérer les entités
        for ent in analysis.get('entites_detectees', []):
            cursor.execute('INSERT INTO entites (candidat_id, texte, type, score) VALUES (?, ?, ?, ?)',
                         (candidat_id, ent['texte'], ent['type'], ent['score']))
        
        # Insérer le résumé
        if analysis.get('resume'):
            cursor.execute('INSERT INTO resumes (candidat_id, resume_text) VALUES (?, ?)',
                         (candidat_id, analysis['resume']))
        
        conn.commit()
        conn.close()
        return candidat_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def get_all_candidats(search="", filter_niveau="Tous"):
    """Récupère tous les candidats avec filtres"""
    conn = sqlite3.connect(DB_NAME)
    query = '''
    SELECT c.id, c.nom, c.email, c.telephone, c.poste_recherche, 
           c.niveau_etude, c.disponibilite, c.date_inscription, 
           c.cv_text, c.score_global, c.niveau_experience
    FROM candidats c
    WHERE 1=1
    '''
    params = []
    
    if search:
        query += " AND (c.nom LIKE ? OR c.poste_recherche LIKE ? OR c.email LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
    
    if filter_niveau != "Tous":
        query += " AND c.niveau_experience = ?"
        params.append(filter_niveau)
    
    query += " ORDER BY c.date_inscription DESC"
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def get_candidat_details(candidat_id):
    """Récupère les détails complets d'un candidat"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM candidats WHERE id = ?', (candidat_id,))
    candidat = cursor.fetchone()
    
    if not candidat:
        conn.close()
        return None
    
    # Compétences
    cursor.execute('SELECT competence FROM competences WHERE candidat_id = ?', (candidat_id,))
    competences = [row[0] for row in cursor.fetchall()]
    
    # Domaines
    cursor.execute('SELECT domaine, score FROM domaines WHERE candidat_id = ?', (candidat_id,))
    domaines = [{'domaine': row[0], 'score': row[1]} for row in cursor.fetchall()]
    
    # Entités
    cursor.execute('SELECT texte, type, score FROM entites WHERE candidat_id = ?', (candidat_id,))
    entites = [{'texte': row[0], 'type': row[1], 'score': row[2]} for row in cursor.fetchall()]
    
    # Résumé
    cursor.execute('SELECT resume_text FROM resumes WHERE candidat_id = ?', (candidat_id,))
    resume_row = cursor.fetchone()
    resume = resume_row[0] if resume_row else None
    
    conn.close()
    
    return {
        'id': candidat[0],
        'nom': candidat[1],
        'email': candidat[2],
        'telephone': candidat[3],
        'poste_recherche': candidat[4],
        'niveau_etude': candidat[5],
        'disponibilite': candidat[6],
        'date_inscription': candidat[7],
        'cv_text': candidat[8],
        'score_global': candidat[9],
        'niveau_experience': candidat[10],
        'competences': competences,
        'domaines': domaines,
        'entites': entites,
        'resume': resume
    }

def supprimer_candidat(candidat_id):
    """Supprime un candidat"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM candidats WHERE id = ?', (candidat_id,))
    conn.commit()
    conn.close()

def get_stats():
    """Récupère les statistiques"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM candidats')
    total = cursor.fetchone()[0]
    
    cursor.execute('SELECT AVG(score_global) FROM candidats')
    avg_score = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT COUNT(*) FROM candidats WHERE cv_text IS NOT NULL AND cv_text != ""')
    with_cv = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM resumes')
    with_analysis = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total': total,
        'avg_score': avg_score,
        'with_cv': with_cv,
        'with_analysis': with_analysis
    }

# Initialiser la base de données
init_database()

# Chargement des modèles Hugging Face
@st.cache_resource
def load_cv_models():
    models = {}
    try:
        st.info("🔄 Chargement du modèle NER...")
        models['ner'] = pipeline("ner", 
                                model="dslim/bert-base-NER",
                                aggregation_strategy="simple")
        
        st.info("🔄 Chargement du modèle de classification...")
        models['classifier'] = pipeline("zero-shot-classification", 
                                       model="facebook/bart-large-mnli")
        
        st.info("🔄 Chargement du modèle de résumé...")
        models['summarizer'] = pipeline("summarization", 
                                       model="facebook/bart-large-cnn",
                                       max_length=150, 
                                       min_length=50)
        
        st.success("✅ Modèles chargés avec succès!")
        return models
    except Exception as e:
        st.error(f"⚠️ Erreur lors du chargement des modèles: {str(e)}")
        st.info("💡 Mode analyse basique activé (sans modèles lourds)")
        return {}

# Chargement d'un dataset exemple depuis Hugging Face
@st.cache_data
def load_sample_dataset():
    try:
        st.info("🔄 Chargement du dataset d'exemple depuis Hugging Face...")
        dataset = load_dataset("jacob-hugging-face/job-descriptions", split="train[:100]")
        st.success(f"✅ Dataset chargé: {len(dataset)} exemples")
        return dataset
    except Exception as e:
        st.warning(f"⚠️ Dataset non disponible: {str(e)}")
        return None

# Charger les modèles au démarrage
with st.spinner("🤖 Initialisation des modèles IA..."):
    models = load_cv_models()

# Fonction d'extraction de texte depuis PDF
def extract_text_from_pdf(pdf_file):
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file.read()))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        st.error(f"Erreur extraction PDF: {str(e)}")
        return None

# Analyse avancée avec modèles Hugging Face
def analyze_cv_with_huggingface(cv_text, models):
    if not cv_text or len(cv_text) < 50:
        return {"error": "Texte trop court pour une analyse"}
    
    analysis = {
        "entites_detectees": [],
        "competences_detectees": [],
        "niveau_experience": "",
        "domaines": [],
        "resume": "",
        "score_global": 0,
        "mots_cles": []
    }
    
    # 1. NER
    if 'ner' in models:
        try:
            entities = models['ner'](cv_text[:1000])
            analysis["entites_detectees"] = [
                {"texte": ent['word'], "type": ent['entity_group'], "score": round(ent['score'], 2)}
                for ent in entities[:10]
            ]
        except Exception as e:
            st.warning(f"NER: {str(e)}")
    
    # 2. Classification
    if 'classifier' in models:
        domaines_possibles = [
            "Software Development & Engineering",
            "Data Science & AI",
            "Marketing & Communication",
            "Finance & Accounting",
            "Human Resources",
            "Design & Creative",
            "Sales & Business Development",
            "Operations & Supply Chain"
        ]
        
        try:
            result = models['classifier'](cv_text[:1000], domaines_possibles, multi_label=True)
            analysis["domaines"] = [
                {"domaine": label, "score": round(score * 100, 2)}
                for label, score in zip(result['labels'][:3], result['scores'][:3])
            ]
        except Exception as e:
            st.warning(f"Classification: {str(e)}")
    
    # 3. Résumé
    if 'summarizer' in models and len(cv_text) > 200:
        try:
            summary = models['summarizer'](cv_text[:1000])
            analysis["resume"] = summary[0]['summary_text']
        except Exception as e:
            st.warning(f"Résumé: {str(e)}")
    
    # 4. Compétences
    competences_tech = {
        "Python": ["python", "django", "flask", "fastapi", "pandas", "numpy"],
        "JavaScript": ["javascript", "react", "vue", "node", "angular", "typescript"],
        "Data Science": ["machine learning", "deep learning", "ai", "tensorflow", "pytorch", "scikit"],
        "Cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "devops"],
        "Database": ["sql", "mysql", "postgresql", "mongodb", "redis"],
        "Mobile": ["android", "ios", "swift", "kotlin", "react native", "flutter"],
        "Web": ["html", "css", "rest", "api", "microservices"],
        "Management": ["scrum", "agile", "project management", "leadership", "team lead"],
    }
    
    cv_lower = cv_text.lower()
    for competence, keywords in competences_tech.items():
        if any(keyword in cv_lower for keyword in keywords):
            analysis["competences_detectees"].append(competence)
            analysis["mots_cles"].extend([k for k in keywords if k in cv_lower])
    
    # 5. Niveau d'expérience
    experience_patterns = {
        "Senior": [r'\b(7|8|9|10|1[1-9]|[2-9]\d)\+?\s*(years?|ans?)', r'senior', r'lead', r'principal', r'architect'],
        "Mid-Level": [r'\b([3-6])\s*(years?|ans?)', r'mid-level', r'intermediate'],
        "Junior": [r'\b([1-2])\s*(years?|ans?)', r'junior', r'associate'],
        "Entry": [r'entry.level', r'graduate', r'intern', r'trainee', r'fresh']
    }
    
    for level, patterns in experience_patterns.items():
        if any(re.search(pattern, cv_lower) for pattern in patterns):
            analysis["niveau_experience"] = level
            break
    
    if not analysis["niveau_experience"]:
        analysis["niveau_experience"] = "Non déterminé"
    
    # 6. Score
    score = 0
    score += len(analysis["competences_detectees"]) * 5
    score += len(analysis["entites_detectees"]) * 2
    if analysis["niveau_experience"] in ["Senior", "Mid-Level"]:
        score += 30
    elif analysis["niveau_experience"] == "Junior":
        score += 15
    score = min(score, 100)
    analysis["score_global"] = score
    
    return analysis

# Interface principale
st.title("🎓 Plateforme de Stages Intelligents")
st.markdown("### Gestion des Utilisateurs avec Base de Données SQLite")

# Afficher l'info de la base de données
if os.path.exists(DB_NAME):
    db_size = os.path.getsize(DB_NAME) / 1024
    st.sidebar.info(f"📊 Base: {db_size:.2f} Ko")

# Sidebar
st.sidebar.title("🧭 Navigation")
page = st.sidebar.radio("", 
                        ["📝 Ajouter un utilisateur", 
                         "👥 Liste des utilisateurs", 
                         "📊 Statistiques",
                         "🗂️ Charger Dataset HF",
                         "🗄️ Gestion BDD"])

st.sidebar.markdown("---")
st.sidebar.markdown("### 🤖 Modèles IA actifs")
for model_name in models.keys():
    st.sidebar.success(f"✅ {model_name.upper()}")

# PAGE: CHARGER DATASET HF
if page == "🗂️ Charger Dataset HF":
    st.header("📚 Importer un Dataset depuis Hugging Face")
    
    st.markdown("""
    Cette page vous permet de charger des exemples de CVs/offres d'emploi depuis Hugging Face 
    pour tester l'application avec des données réelles.
    """)
    
    if st.button("📥 Charger le dataset d'exemple", type="primary"):
        with st.spinner("Téléchargement en cours..."):
            dataset = load_sample_dataset()
            
            if dataset:
                st.success(f"✅ {len(dataset)} exemples chargés!")
                
                st.subheader("Aperçu du dataset")
                df = pd.DataFrame(dataset[:5])
                st.dataframe(df)
                
                if st.checkbox("Importer automatiquement dans la base de données"):
                    imported = 0
                    for idx, item in enumerate(dataset[:10]):
                        candidat_id = ajouter_candidat(
                            nom=f"Candidat Dataset {idx+1}",
                            email=f"candidat{idx+1}@example.com",
                            telephone="N/A",
                            poste=item.get('job_title', 'Poste non spécifié'),
                            niveau="Non spécifié",
                            disponibilite=str(datetime.now().date()),
                            cv_text=str(item.get('description', ''))[:1000],
                            analysis={}
                        )
                        if candidat_id:
                            imported += 1
                    
                    st.success(f"✅ {imported} candidats importés dans la BDD!")
                    st.balloons()

# PAGE: CRÉER
elif page == "📝 Ajouter un utilisateur":
    st.header("Ajouter un nouveau candidat")
    
    col1, col2 = st.columns(2)
    
    with col1:
        nom = st.text_input("Nom complet *")
        email = st.text_input("Email *")
        telephone = st.text_input("Téléphone")
    
    with col2:
        poste_recherche = st.text_input("Poste recherché *")
        niveau_etude = st.selectbox("Niveau d'études", 
                                     ["Bac", "Licence", "Master", "Doctorat", "Ingénieur", "Autre"])
        disponibilite = st.date_input("Disponibilité")
    
    st.markdown("---")
    st.subheader("📄 Upload du CV")
    
    cv_file = st.file_uploader("Choisir un fichier PDF", type=['pdf'])
    cv_text_manual = st.text_area("Ou collez le texte du CV ici", height=200,
                                   placeholder="Ex: Développeur Full Stack avec 5 ans d'expérience...")
    
    if st.button("🚀 Analyser avec IA et Enregistrer", type="primary"):
        if not nom or not email or not poste_recherche:
            st.error("⚠️ Veuillez remplir tous les champs obligatoires (*)")
        else:
            cv_text = ""
            if cv_file:
                cv_text = extract_text_from_pdf(cv_file)
                if cv_text:
                    st.success("✅ CV PDF extrait avec succès!")
            elif cv_text_manual:
                cv_text = cv_text_manual
            
            if cv_text:
                with st.spinner("🤖 Analyse IA en cours..."):
                    analysis = analyze_cv_with_huggingface(cv_text, models)
            else:
                analysis = {}
            
            candidat_id = ajouter_candidat(nom, email, telephone, poste_recherche, 
                                          niveau_etude, str(disponibilite), cv_text, analysis)
            
            if candidat_id:
                st.success(f"✅ Candidat enregistré dans la BDD (ID: {candidat_id})")
                
                if analysis and not analysis.get('error'):
                    st.markdown("### 🎯 Résultats de l'analyse IA")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Score Global", f"{analysis.get('score_global', 0)}%")
                    with col2:
                        st.metric("Niveau", analysis.get('niveau_experience', 'N/A'))
                    with col3:
                        st.metric("Compétences", len(analysis.get('competences_detectees', [])))
                    with col4:
                        st.metric("Entités", len(analysis.get('entites_detectees', [])))
                    
                    if analysis.get('resume'):
                        st.markdown("#### 📝 Résumé automatique (BART)")
                        st.info(analysis['resume'])
                    
                    if analysis.get('competences_detectees'):
                        st.markdown("#### 💼 Compétences détectées")
                        st.write(", ".join([f"`{c}`" for c in analysis['competences_detectees']]))
                    
                    if analysis.get('domaines'):
                        st.markdown("#### 🎯 Domaines d'expertise")
                        for domaine in analysis['domaines']:
                            st.progress(domaine['score']/100, text=f"{domaine['domaine']}: {domaine['score']}%")
                    
                    if analysis.get('entites_detectees'):
                        st.markdown("#### 🏷️ Entités extraites (NER)")
                        for ent in analysis['entites_detectees'][:5]:
                            st.write(f"- **{ent['texte']}** ({ent['type']}) - Confiance: {ent['score']}")
            else:
                st.error("❌ Erreur: Email déjà existant!")

# PAGE: LIRE
elif page == "👥 Liste des utilisateurs":
    st.header("Liste des candidats")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("🔍 Rechercher", "")
    with col2:
        filter_niveau = st.selectbox("Filtrer par niveau", 
                                    ["Tous", "Senior", "Mid-Level", "Junior", "Entry", "Non déterminé"])
    
    candidats_df = get_all_candidats(search, filter_niveau)
    
    if candidats_df.empty:
        st.info("Aucun candidat trouvé.")
    else:
        st.write(f"**Total: {len(candidats_df)} candidat(s)**")
        
        for _, row in candidats_df.iterrows():
            with st.expander(f"👤 {row['nom']} - {row['poste_recherche']} (Score: {row['score_global']}%)"):
                details = get_candidat_details(row['id'])
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**📧 Email:** {details['email']}")
                    st.write(f"**📱 Téléphone:** {details['telephone']}")
                    st.write(f"**🎓 Niveau:** {details['niveau_etude']}")
                    st.write(f"**📅 Disponibilité:** {details['disponibilite']}")
                    st.write(f"**🕒 Inscription:** {details['date_inscription']}")
                    st.write(f"**🎯 Score: {details['score_global']}% | Niveau: {details['niveau_experience']}**")
                    
                    if details['competences']:
                        st.write(f"**💼 Compétences:** {', '.join([f'`{c}`' for c in details['competences']])}")
                    
                    if details['resume']:
                        with st.expander("📝 Voir le résumé IA"):
                            st.info(details['resume'])
                
                with col2:
                    if st.button("🗑️ Supprimer", key=f"del_{row['id']}"):
                        supprimer_candidat(row['id'])
                        st.success("✅ Supprimé!")
                        st.rerun()

# PAGE: STATISTIQUES
elif page == "📊 Statistiques":
    st.header("📊 Statistiques et Analyses")
    
    stats = get_stats()
    
    if stats['total'] == 0:
        st.info("Aucune donnée à afficher.")
    else:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Candidats", stats['total'])
        with col2:
            st.metric("Score Moyen", f"{stats['avg_score']:.1f}%")
        with col3:
            st.metric("CVs Analysés", stats['with_cv'])
        with col4:
            st.metric("Analyses IA", stats['with_analysis'])
        
        conn = sqlite3.connect(DB_NAME)
        
        st.subheader("📈 Répartition par niveau d'expérience")
        niveaux_df = pd.read_sql_query(
            "SELECT niveau_experience, COUNT(*) as count FROM candidats GROUP BY niveau_experience",
            conn
        )
        if not niveaux_df.empty:
            st.bar_chart(niveaux_df.set_index('niveau_experience'))
        
        st.subheader("💼 Top 10 Compétences")
        comp_df = pd.read_sql_query(
            "SELECT competence, COUNT(*) as count FROM competences GROUP BY competence ORDER BY count DESC LIMIT 10",
            conn
        )
        if not comp_df.empty:
            st.bar_chart(comp_df.set_index('competence'))
        
        st.subheader("🎯 Domaines les plus représentés")
        dom_df = pd.read_sql_query(
            "SELECT domaine, COUNT(*) as count FROM domaines GROUP BY domaine ORDER BY count DESC",
            conn
        )
        if not dom_df.empty:
            st.bar_chart(dom_df.set_index('domaine'))
        
        conn.close()

# PAGE: GESTION BDD
else:
    st.header("🗄️ Gestion de la Base de Données")
    
    stats = get_stats()
    
    st.info(f"""
    **Fichier:** `{DB_NAME}`  
    **Taille:** {os.path.getsize(DB_NAME) / 1024:.2f} Ko  
    **Candidats:** {stats['total']}  
    **Analyses complètes:** {stats['with_analysis']}
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Exporter CSV", type="primary"):
            conn = sqlite3.connect(DB_NAME)
            df = pd.read_sql_query("SELECT * FROM candidats", conn)
            conn.close()
            
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("💾 Télécharger candidats.csv", csv, "candidats.csv", "text/csv")
    
    with col2:
        if st.button("🔄 Réinitialiser BDD"):
            if st.checkbox("⚠️ Confirmer"):
                conn = sqlite3.connect(DB_NAME)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM candidats")
                conn.commit()
                conn.close()
                st.success("✅ BDD réinitialisée!")
                st.rerun()
    
    with col3:
        if st.button("📊 Structure SQL"):
            st.code("""
CREATE TABLE candidats (
    id, nom, email, telephone,
    poste_recherche, niveau_etude,
    disponibilite, cv_text,
    score_global, niveau_experience
);
CREATE TABLE competences (...);
CREATE TABLE domaines (...);
CREATE TABLE entites (...);
CREATE TABLE resumes (...);
            """, language="sql")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 🗄️ Technologies")
st.sidebar.markdown("- SQLite (persistance)")
st.sidebar.markdown("- Hugging Face")
st.sidebar.markdown("- Streamlit")