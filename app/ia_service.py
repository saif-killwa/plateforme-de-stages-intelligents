# app/ia_service.py
import logging
import re
from typing import List, Dict

logger = logging.getLogger(__name__)

class IAService:
    """
    Service IA pour générer des résumés intelligents d'offres de stage
    Utilise des techniques d'extraction et de NLP basiques mais efficaces
    """
    
    def __init__(self):
        logger.info("✅ Service IA initialisé (extraction intelligente)")
        
        # Dictionnaire de mots-clés par catégorie
        self.tech_keywords = {
            'frontend': ['react', 'angular', 'vue', 'javascript', 'typescript', 'html', 'css', 'frontend'],
            'backend': ['python', 'java', 'node', 'django', 'spring', 'fastapi', 'backend', 'api'],
            'mobile': ['android', 'ios', 'flutter', 'react native', 'mobile', 'swift', 'kotlin'],
            'data': ['data', 'sql', 'mongodb', 'postgresql', 'mysql', 'analyse', 'big data'],
            'devops': ['docker', 'kubernetes', 'aws', 'azure', 'devops', 'ci/cd', 'jenkins'],
            'design': ['ui/ux', 'design', 'figma', 'photoshop', 'graphisme', 'illustrator']
        }
        
        self.domaines = [
            'développement', 'marketing', 'communication', 'data', 'design',
            'commercial', 'ressources humaines', 'finance', 'gestion'
        ]
    
    def generer_resume(self, texte: str, titre: str = "", entreprise: str = "") -> str:
        """
        Génère un résumé structuré et intelligent de l'offre de stage
        
        Args:
            texte: Description complète de l'offre
            titre: Titre de l'offre (optionnel)
            entreprise: Nom de l'entreprise (optionnel)
            
        Returns:
            Résumé structuré et concis
        """
        try:
            texte_lower = texte.lower()
            resume_elements = []
            
            # 1. Type de poste (depuis le titre ou la description)
            type_poste = self._extraire_type_poste(texte_lower, titre.lower() if titre else "")
            if type_poste:
                resume_elements.append(type_poste)
            
            # 2. Durée du stage
            duree = self._extraire_duree(texte_lower)
            if duree:
                resume_elements.append(f"Durée: {duree}")
            
            # 3. Technologies/Compétences principales
            competences = self._extraire_competences(texte_lower)
            if competences:
                resume_elements.append(f"Compétences: {', '.join(competences[:4])}")
            
            # 4. Avantages (embauche, rémunération, etc.)
            avantages = self._extraire_avantages(texte_lower)
            if avantages:
                resume_elements.append(avantages)
            
            # 5. Missions principales (extraction des verbes d'action)
            missions = self._extraire_missions(texte)
            if missions:
                resume_elements.append(f"Missions: {missions}")
            
            # Construire le résumé final
            if resume_elements:
                resume = " • ".join(resume_elements)
                return self._nettoyer_resume(resume)
            else:
                # Fallback : extraction des 2 premières phrases significatives
                return self._resume_fallback(texte)
                
        except Exception as e:
            logger.error(f"Erreur génération résumé: {e}")
            return self._resume_fallback(texte)
    
    def _extraire_type_poste(self, texte: str, titre: str) -> str:
        """Identifier le type de poste"""
        texte_complet = f"{titre} {texte}"
        
        if any(word in texte_complet for word in ['développeur', 'developer', 'dev', 'programmeur']):
            if 'full stack' in texte_complet:
                return "Stage Développeur Full Stack"
            elif any(word in texte_complet for word in ['frontend', 'front-end', 'react', 'angular', 'vue']):
                return "Stage Développeur Frontend"
            elif any(word in texte_complet for word in ['backend', 'back-end', 'api']):
                return "Stage Développeur Backend"
            else:
                return "Stage Développeur"
        
        elif any(word in texte_complet for word in ['data scientist', 'data analyst', 'data']):
            return "Stage Data Analyst"
        
        elif any(word in texte_complet for word in ['designer', 'design', 'ui/ux', 'graphique']):
            return "Stage Designer"
        
        elif any(word in texte_complet for word in ['marketing', 'communication']):
            return "Stage Marketing/Communication"
        
        elif any(word in texte_complet for word in ['commercial', 'vente', 'business']):
            return "Stage Commercial"
        
        return ""
    
    def _extraire_duree(self, texte: str) -> str:
        """Extraire la durée du stage"""
        patterns = [
            r'(\d+)\s*mois',
            r'(\d+)\s*semaines?',
            r'(\d+)\s*ans?',
            r'(trois|six|douze)\s*mois'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, texte)
            if match:
                duree = match.group(1)
                if duree == 'trois':
                    duree = '3'
                elif duree == 'six':
                    duree = '6'
                elif duree == 'douze':
                    duree = '12'
                
                if 'mois' in match.group(0):
                    return f"{duree} mois"
                elif 'semaine' in match.group(0):
                    return f"{duree} semaines"
                elif 'an' in match.group(0):
                    return f"{duree} an(s)"
        
        return ""
    
    def _extraire_competences(self, texte: str) -> List[str]:
        """Extraire les compétences techniques mentionnées"""
        competences_trouvees = []
        
        for categorie, keywords in self.tech_keywords.items():
            for keyword in keywords:
                if keyword in texte and keyword not in competences_trouvees:
                    competences_trouvees.append(keyword.title())
                    if len(competences_trouvees) >= 5:  # Limiter à 5 compétences
                        return competences_trouvees
        
        return competences_trouvees
    
    def _extraire_avantages(self, texte: str) -> str:
        """Extraire les avantages (embauche, gratification, etc.)"""
        avantages = []
        
        if any(word in texte for word in ['embauche', 'cdi', 'recrutement', 'pérennisation']):
            avantages.append("possibilité d'embauche")
        
        if any(word in texte for word in ['gratification', 'rémunération', 'indemnité', 'payé']):
            avantages.append("rémunéré")
        
        if any(word in texte for word in ['télétravail', 'remote', 'distance', 'hybride']):
            avantages.append("télétravail possible")
        
        if any(word in texte for word in ['formation', 'accompagnement', 'mentorat', 'encadrement']):
            avantages.append("formation assurée")
        
        if avantages:
            return "Avantages: " + ", ".join(avantages)
        
        return ""
    
    def _extraire_missions(self, texte: str) -> str:
        """Extraire les missions principales (verbes d'action)"""
        verbes_action = [
            'développer', 'concevoir', 'créer', 'implémenter', 'réaliser',
            'participer', 'collaborer', 'contribuer', 'travailler',
            'analyser', 'optimiser', 'tester', 'maintenir', 'gérer'
        ]
        
        missions = []
        phrases = texte.split('.')
        
        for phrase in phrases[:5]:  # Analyser seulement les 5 premières phrases
            phrase_lower = phrase.lower()
            for verbe in verbes_action:
                if verbe in phrase_lower and len(phrase.strip()) > 20:
                    # Extraire la partie pertinente
                    mission = phrase.strip()[:80]  # Limiter à 80 caractères
                    if mission not in missions:
                        missions.append(mission)
                    break
            
            if len(missions) >= 2:  # Limiter à 2 missions
                break
        
        if missions:
            return missions[0] + "..."
        
        return ""
    
    def _resume_fallback(self, texte: str) -> str:
        """Résumé de secours si l'extraction échoue"""
        # Prendre les 2-3 premières phrases significatives
        phrases = [p.strip() for p in texte.split('.') if len(p.strip()) > 30]
        
        if len(phrases) >= 2:
            resume = '. '.join(phrases[:2]) + '.'
        elif len(phrases) == 1:
            resume = phrases[0] + '.'
        else:
            resume = texte[:200].strip() + '...'
        
        return resume
    
    def _nettoyer_resume(self, resume: str) -> str:
        """Nettoyer et formater le résumé final"""
        # Limiter la longueur totale
        if len(resume) > 300:
            resume = resume[:297] + '...'
        
        # Capitaliser la première lettre
        if resume and resume[0].islower():
            resume = resume[0].upper() + resume[1:]
        
        return resume

# Instance globale du service IA
ia_service = IAService()