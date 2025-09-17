from functools import wraps
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.user import User

def subscription_required(f):
    """
    Decorator que verifica se o usuário tem assinatura ativa
    Deve ser usado junto com @jwt_required()
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({'error': 'Usuário não encontrado'}), 404
            
            if not user.has_active_subscription():
                return jsonify({
                    'error': 'Assinatura necessária',
                    'message': 'Você precisa de uma assinatura ativa para acessar este conteúdo',
                    'subscription_status': user.subscription_status,
                    'subscription_required': True
                }), 403
            
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': 'Erro interno do servidor'}), 500
    
    return decorated_function

def admin_required(f):
    """
    Decorator que verifica se o usuário é administrador
    Deve ser usado junto com @jwt_required()
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({'error': 'Usuário não encontrado'}), 404
            
            # Verifica se é admin (pode ser implementado com campo is_admin no modelo User)
            # Por enquanto, vamos usar um email específico como admin
            admin_emails = ['admin@electronics.com']  # Configure conforme necessário
            
            if user.email not in admin_emails:
                return jsonify({
                    'error': 'Acesso negado',
                    'message': 'Você não tem permissão para acessar este recurso'
                }), 403
            
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': 'Erro interno do servidor'}), 500
    
    return decorated_function

