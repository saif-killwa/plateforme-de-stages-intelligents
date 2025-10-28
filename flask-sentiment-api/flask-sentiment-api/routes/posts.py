from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database.database import get_db_context
from database.models import Post, User, Comment
from services.sentiment_service import SentimentAnalyzer
import logging

logger = logging.getLogger(__name__)

posts_bp = Blueprint('posts', __name__)
sentiment_analyzer = SentimentAnalyzer()


# ==================== POSTS ====================

@posts_bp.route('', methods=['GET'])
def get_posts():
    """Obtenir tous les posts avec pagination"""
    try:
        # Paramètres de pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        sentiment_filter = request.args.get('sentiment', None)

        with get_db_context() as db:
            # Query de base
            query = db.query(Post)

            # Filtrer par sentiment si spécifié
            if sentiment_filter:
                query = query.filter(Post.sentiment_label == sentiment_filter)

            # Pagination
            total = query.count()
            posts = query.order_by(Post.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()

            return jsonify({
                "success": True,
                "data": [post.to_dict() for post in posts],
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "pages": (total + per_page - 1) // per_page
                }
            })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@posts_bp.route('/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Obtenir un post par ID"""
    try:
        with get_db_context() as db:
            post = db.query(Post).filter(Post.id == post_id).first()

            if not post:
                return jsonify({"error": "Post non trouvé"}), 404

            return jsonify({
                "success": True,
                "data": post.to_dict()
            })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@posts_bp.route('', methods=['POST'])
def create_post():
    """Créer un nouveau post avec analyse de sentiment"""
    try:
        data = request.get_json()

        # Validation
        if not data or 'content' not in data or 'user_id' not in data:
            return jsonify({"error": "Les champs 'content' et 'user_id' sont requis"}), 400

        with get_db_context() as db:
            # Vérifier si l'utilisateur existe
            user = db.query(User).filter(User.id == data['user_id']).first()
            if not user:
                return jsonify({"error": "Utilisateur non trouvé"}), 404

            # Analyser le sentiment
            try:
                logger.info(f"🔍 Analyse du texte: {data['content'][:80]}")
                sentiment_result = sentiment_analyzer.analyze_text(data['content'])
                logger.info(f"✅ Résultat analyse: {sentiment_result}")
            except Exception as ae:
                logger.error(f"Erreur pendant l'analyse de sentiment: {ae}")
                import traceback
                traceback.print_exc()
                # si l'analyse échoue, on continue avec valeurs par défaut
                sentiment_result = {
                    'sentiment': 'neutral',
                    'score': 0.0,
                    'confidence': 0.0,
                    'original_label': ''
                }

            # Créer le post
            post = Post(
                user_id=data['user_id'],
                content=data['content'],
                sentiment_score=sentiment_result.get('score', 0.0),
                sentiment_label=sentiment_result.get('sentiment', 'neutral'),
                sentiment_confidence=sentiment_result.get('confidence', 0.0),
                original_label=sentiment_result.get('original_label', '')
            )

            logger.info(f"📝 Post créé avec sentiment_label: {post.sentiment_label}")

            db.add(post)
            db.flush()  # pour peupler post.id sans commit

            post_dict = post.to_dict()

            return jsonify({
                "success": True,
                "message": "Post créé avec succès",
                "data": post_dict
            }), 201
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@posts_bp.route('/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    """Mettre à jour un post"""
    try:
        data = request.get_json()

        with get_db_context() as db:
            post = db.query(Post).filter(Post.id == post_id).first()

            if not post:
                return jsonify({"error": "Post non trouvé"}), 404

            # Mettre à jour le contenu si fourni
            if data and 'content' in data:
                post.content = data['content']

                # Réanalyser le sentiment
                sentiment_result = sentiment_analyzer.analyze_text(data['content'])
                post.sentiment_score = sentiment_result['score']
                post.sentiment_label = sentiment_result['sentiment']
                post.sentiment_confidence = sentiment_result['confidence']
                post.original_label = sentiment_result['original_label']

            # Mettre à jour le statut de modération si fourni
            if data and 'is_moderated' in data:
                post.is_moderated = data['is_moderated']

            db.flush()

            return jsonify({
                "success": True,
                "message": "Post mis à jour",
                "data": post.to_dict()
            })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@posts_bp.route('/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    """Supprimer un post"""
    try:
        with get_db_context() as db:
            post = db.query(Post).filter(Post.id == post_id).first()

            if not post:
                return jsonify({"error": "Post non trouvé"}), 404

            db.delete(post)
            db.flush()

            return jsonify({
                "success": True,
                "message": "Post supprimé"
            })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== STATISTIQUES ====================

@posts_bp.route('/stats', methods=['GET'])
def get_stats():
    """Obtenir les statistiques des sentiments"""
    try:
        with get_db_context() as db:
            total_posts = db.query(Post).count()
            positive = db.query(Post).filter(Post.sentiment_label == 'positive').count()
            negative = db.query(Post).filter(Post.sentiment_label == 'negative').count()
            neutral = db.query(Post).filter(Post.sentiment_label == 'neutral').count()
        
        return jsonify({
            "success": True,
            "data": {
                "total_posts": total_posts,
                "sentiments": {
                    "positive": positive,
                    "negative": negative,
                    "neutral": neutral
                },
                "percentages": {
                    "positive": round((positive / total_posts * 100) if total_posts > 0 else 0, 2),
                    "negative": round((negative / total_posts * 100) if total_posts > 0 else 0, 2),
                    "neutral": round((neutral / total_posts * 100) if total_posts > 0 else 0, 2)
                }
            }
        })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== USERS ====================

@posts_bp.route('/users', methods=['POST'])
def create_user():
    """Créer un nouvel utilisateur"""
    try:
        data = request.get_json()

        if not data or 'username' not in data or 'email' not in data:
            return jsonify({"error": "Les champs 'username' et 'email' sont requis"}), 400

        with get_db_context() as db:
            # Vérifier si l'utilisateur existe déjà
            existing = db.query(User).filter(
                (User.username == data['username']) | (User.email == data['email'])
            ).first()

            if existing:
                return jsonify({"error": "Utilisateur ou email déjà existant"}), 400

            user = User(
                username=data['username'],
                email=data['email']
            )

            db.add(user)
            db.flush()

            return jsonify({
                "success": True,
                "message": "Utilisateur créé",
                "data": user.to_dict()
            }), 201
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@posts_bp.route('/users', methods=['GET'])
def get_users():
    """Obtenir tous les utilisateurs"""
    try:
        with get_db_context() as db:
            users = db.query(User).all()

            return jsonify({
                "success": True,
                "data": [user.to_dict() for user in users]
            })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500