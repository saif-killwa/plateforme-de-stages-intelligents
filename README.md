✨ Fonctionnalités principales
1. CRUD Complet

✅ Create : Ajouter des candidats avec leurs informations
📖 Read : Consulter la liste avec recherche et filtres
✏️ Update : Modifier les informations des candidats
🗑️ Delete : Supprimer des candidats

2. Analyse IA de CV (Hugging Face)

Détection automatique des compétences techniques
Classification du niveau d'expérience (Débutant → Senior)
Identification des domaines d'expertise via zero-shot classification
Calcul d'un score global du profil

3. Gestion des CV

Upload de CV en format PDF avec extraction automatique
Possibilité de coller le texte directement
Analyse en temps réel avec feedback visuel

4. Statistiques et Tableaux de bord

Vue d'ensemble des candidats
Graphiques de répartition
Top compétences détectées

🎯 Améliorations possibles

Base de données réelle : Intégrer SQLite ou PostgreSQL
Modèles plus spécialisés : Utiliser des modèles HF spécifiques pour les CV
Matching stages : Ajouter une fonctionnalité de recommandation
Export de données : Générer des rapports PDF/Excel 

🎯 Nouveautés avec Hugging Face
1. Modèles IA utilisés :

BERT NER (dslim/bert-base-NER) : Extraction d'entités (noms, organisations, lieux)
BART Classification (facebook/bart-large-mnli) : Classification des domaines d'expertise
BART Summarization (facebook/bart-large-cnn) : Résumé automatique des CV

2. Dataset Hugging Face :

Nouvelle page "🗂️ Charger Dataset HF"
Import automatique de données d'exemple depuis HF
Exemple : jacob-hugging-face/job-descriptions

3. Analyses avancées :

✅ Extraction d'entités nommées (NER)
✅ Résumé automatique du CV
✅ Classification multi-domaines
✅ Score de confiance pour chaque prédiction

lateforme_stages_ia/
│
├── app.py                    # ← Code principal
├── requirements.txt          # ← Dépendances
├── README.md                # ← Documentation
├── data/                    # ← Dossier pour les données
├── models/                  # ← Dossier pour les modèles
├── utils/                   # ← Dossier pour fonctions utiles
└── venv/   # ← Environnement virtuel (si créé)

🆕 Nouveautés ajoutées à votre code
✅ Base de données SQLite complète

5 tables relationnelles (candidats, compétences, domaines, entités, résumés)
Persistance automatique des données
Relations CASCADE pour la suppression

✅ Nouvelle page "🗄️ Gestion BDD"

Export CSV des candidats
Réinitialisation de la base
Visualisation de la structure SQL
Stats de la base de données

✅ Fonctions CRUD

ajouter_candidat() : Sauvegarde dans SQLite
get_all_candidats() : Lecture avec filtres
get_candidat_details() : Détails complets
supprimer_candidat() : Suppression CASCADE
🆕 Nouveautés ajoutées à votre code
✅ Base de données SQLite complète

5 tables relationnelles (candidats, compétences, domaines, entités, résumés)
Persistance automatique des données
Relations CASCADE pour la suppression

✅ Nouvelle page "🗄️ Gestion BDD"

Export CSV des candidats
Réinitialisation de la base
Visualisation de la structure SQL
Stats de la base de données

✅ Fonctions CRUD

ajouter_candidat() : Sauvegarde dans SQLite
get_all_candidats() : Lecture avec filtres
get_candidat_details() : Détails complets
supprimer_candidat() : Suppression CASCADE
🆕 Nouveautés ajoutées à votre code
✅ Base de données SQLite complète

5 tables relationnelles (candidats, compétences, domaines, entités, résumés)
Persistance automatique des données
Relations CASCADE pour la suppression

✅ Nouvelle page "🗄️ Gestion BDD"

Export CSV des candidats
Réinitialisation de la base
Visualisation de la structure SQL
Stats de la base de données

✅ Fonctions CRUD

ajouter_candidat() : Sauvegarde dans SQLite
get_all_candidats() : Lecture avec filtres
get_candidat_details() : Détails complets
supprimer_candidat() : Suppression CASCADE
get_stats() : Statistiques en temps réel depuis la BDD

✅ Intégration Dataset Hugging Face → BDD

Les datasets importés sont maintenant sauvegardés dans SQLite
Plus de perte de données au redémarrage !

✅ Statistiques avancées

Graphiques basés sur les vraies données SQL
Top compétences depuis la table competences
Répartition des domaines depuis la table domaines
