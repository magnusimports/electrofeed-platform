from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import stripe
import os

from src.models.user import db, User
from src.models.subscription import Subscription

payment_bp = Blueprint('payment', __name__)

# Configuração do Stripe
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')

# Planos de assinatura
SUBSCRIPTION_PLANS = {
    'monthly': {
        'name': 'Plano Mensal',
        'price': 2999,  # R$ 29,99 em centavos
        'currency': 'brl',
        'interval': 'month',
        'duration_days': 30
    },
    'annual': {
        'name': 'Plano Anual',
        'price': 29999,  # R$ 299,99 em centavos
        'currency': 'brl',
        'interval': 'year',
        'duration_days': 365
    }
}

@payment_bp.route('/plans', methods=['GET'])
def get_plans():
    """Retorna os planos de assinatura disponíveis"""
    try:
        plans = []
        for plan_id, plan_data in SUBSCRIPTION_PLANS.items():
            plans.append({
                'id': plan_id,
                'name': plan_data['name'],
                'price': plan_data['price'],
                'currency': plan_data['currency'],
                'interval': plan_data['interval'],
                'price_formatted': f"R$ {plan_data['price'] / 100:.2f}".replace('.', ',')
            })
        
        return jsonify({'plans': plans}), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@payment_bp.route('/create-payment-intent', methods=['POST'])
@jwt_required()
def create_payment_intent():
    """Cria um Payment Intent do Stripe"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        data = request.get_json()
        plan_type = data.get('plan_type')
        
        if plan_type not in SUBSCRIPTION_PLANS:
            return jsonify({'error': 'Plano inválido'}), 400
        
        plan = SUBSCRIPTION_PLANS[plan_type]
        
        # Cria Payment Intent no Stripe
        intent = stripe.PaymentIntent.create(
            amount=plan['price'],
            currency=plan['currency'],
            metadata={
                'user_id': user.id,
                'plan_type': plan_type,
                'user_email': user.email
            }
        )
        
        return jsonify({
            'client_secret': intent.client_secret,
            'plan': {
                'type': plan_type,
                'name': plan['name'],
                'price': plan['price'],
                'currency': plan['currency']
            }
        }), 200
        
    except stripe.error.StripeError as e:
        return jsonify({'error': f'Erro no Stripe: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@payment_bp.route('/confirm-payment', methods=['POST'])
@jwt_required()
def confirm_payment():
    """Confirma o pagamento e ativa a assinatura"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        data = request.get_json()
        payment_intent_id = data.get('payment_intent_id')
        
        if not payment_intent_id:
            return jsonify({'error': 'ID do Payment Intent é obrigatório'}), 400
        
        # Recupera o Payment Intent do Stripe
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if intent.status != 'succeeded':
            return jsonify({'error': 'Pagamento não foi processado com sucesso'}), 400
        
        # Verifica se o pagamento é para este usuário
        if intent.metadata.get('user_id') != user.id:
            return jsonify({'error': 'Pagamento não pertence a este usuário'}), 403
        
        plan_type = intent.metadata.get('plan_type')
        if plan_type not in SUBSCRIPTION_PLANS:
            return jsonify({'error': 'Tipo de plano inválido'}), 400
        
        plan = SUBSCRIPTION_PLANS[plan_type]
        
        # Calcula data de expiração
        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=plan['duration_days'])
        
        # Cria nova assinatura
        subscription = Subscription(
            user_id=user.id,
            plan_type=plan_type,
            status='active',
            payment_id=payment_intent_id,
            start_date=start_date,
            end_date=end_date
        )
        
        # Atualiza status do usuário
        user.subscription_status = 'active'
        user.subscription_end_date = end_date
        user.updated_at = datetime.utcnow()
        
        db.session.add(subscription)
        db.session.commit()
        
        return jsonify({
            'message': 'Assinatura ativada com sucesso',
            'subscription': subscription.to_dict(),
            'user': user.to_dict()
        }), 200
        
    except stripe.error.StripeError as e:
        db.session.rollback()
        return jsonify({'error': f'Erro no Stripe: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro interno do servidor'}), 500

@payment_bp.route('/webhook', methods=['POST'])
def stripe_webhook():
    """Webhook do Stripe para processar eventos"""
    try:
        payload = request.get_data()
        sig_header = request.headers.get('Stripe-Signature')
        endpoint_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
        
        if not endpoint_secret:
            return jsonify({'error': 'Webhook secret não configurado'}), 400
        
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, endpoint_secret
            )
        except ValueError:
            return jsonify({'error': 'Payload inválido'}), 400
        except stripe.error.SignatureVerificationError:
            return jsonify({'error': 'Assinatura inválida'}), 400
        
        # Processa diferentes tipos de eventos
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            # Lógica adicional se necessário
            
        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            # Lógica para pagamento falhado
            
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@payment_bp.route('/subscription-status', methods=['GET'])
@jwt_required()
def get_subscription_status():
    """Retorna status detalhado da assinatura"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        # Busca assinatura ativa
        active_subscription = Subscription.query.filter_by(
            user_id=user.id,
            status='active'
        ).order_by(Subscription.created_at.desc()).first()
        
        # Calcula dias restantes
        days_remaining = 0
        if user.subscription_end_date:
            delta = user.subscription_end_date - datetime.utcnow()
            days_remaining = max(0, delta.days)
        
        return jsonify({
            'user': user.to_dict(),
            'subscription': active_subscription.to_dict() if active_subscription else None,
            'has_active_subscription': user.has_active_subscription(),
            'days_remaining': days_remaining,
            'available_plans': [
                {
                    'id': plan_id,
                    'name': plan_data['name'],
                    'price': plan_data['price'],
                    'price_formatted': f"R$ {plan_data['price'] / 100:.2f}".replace('.', ','),
                    'interval': plan_data['interval']
                }
                for plan_id, plan_data in SUBSCRIPTION_PLANS.items()
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@payment_bp.route('/cancel-subscription', methods=['POST'])
@jwt_required()
def cancel_subscription():
    """Cancela a assinatura do usuário"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        # Busca assinatura ativa
        active_subscription = Subscription.query.filter_by(
            user_id=user.id,
            status='active'
        ).first()
        
        if not active_subscription:
            return jsonify({'error': 'Nenhuma assinatura ativa encontrada'}), 404
        
        # Cancela assinatura (mantém acesso até o fim do período)
        active_subscription.status = 'cancelled'
        db.session.commit()
        
        return jsonify({
            'message': 'Assinatura cancelada com sucesso. Você manterá acesso até o fim do período pago.',
            'subscription': active_subscription.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro interno do servidor'}), 500

