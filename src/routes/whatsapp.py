from flask import Blueprint, request, jsonify
from datetime import datetime
import os
import re
import json

from src.models.user import db
from src.models.supplier import Supplier
from src.models.product import Product
from src.models.whatsapp_message import WhatsappMessage

whatsapp_bp = Blueprint('whatsapp', __name__)

# Token de verificação do WhatsApp
VERIFY_TOKEN = os.getenv('WHATSAPP_VERIFY_TOKEN', 'your-verify-token')

@whatsapp_bp.route('/webhook', methods=['GET'])
def verify_webhook():
    """Verificação do webhook do WhatsApp"""
    try:
        # Parâmetros de verificação do WhatsApp
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            return challenge, 200
        else:
            return 'Forbidden', 403
            
    except Exception as e:
        return 'Error', 400

@whatsapp_bp.route('/webhook', methods=['POST'])
def receive_message():
    """Recebe mensagens do WhatsApp"""
    try:
        data = request.get_json()
        
        # Verifica se há mensagens na requisição
        if 'entry' not in data:
            return jsonify({'status': 'no_entry'}), 200
        
        for entry in data['entry']:
            if 'changes' not in entry:
                continue
                
            for change in entry['changes']:
                if change.get('field') != 'messages':
                    continue
                    
                value = change.get('value', {})
                messages = value.get('messages', [])
                
                for message in messages:
                    process_message(message, value)
        
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        print(f"Erro ao processar webhook: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def process_message(message, value):
    """Processa uma mensagem individual do WhatsApp"""
    try:
        # Extrai informações da mensagem
        from_number = message.get('from', '')
        message_type = message.get('type', '')
        timestamp = message.get('timestamp', '')
        
        # Processa apenas mensagens de texto
        if message_type != 'text':
            return
        
        text_content = message.get('text', {}).get('body', '')
        
        # Busca ou cria fornecedor
        supplier = get_or_create_supplier(from_number, value)
        
        if not supplier:
            return
        
        # Salva mensagem no banco
        whatsapp_message = WhatsappMessage(
            supplier_id=supplier.id,
            message_content=text_content,
            processed=False
        )
        
        db.session.add(whatsapp_message)
        db.session.commit()
        
        # Processa produtos da mensagem
        products_extracted = extract_products_from_message(text_content, supplier.id, whatsapp_message.id)
        
        # Atualiza contador de produtos extraídos
        whatsapp_message.products_extracted = products_extracted
        whatsapp_message.processed = True
        whatsapp_message.processed_at = datetime.utcnow()
        
        db.session.commit()
        
    except Exception as e:
        print(f"Erro ao processar mensagem: {str(e)}")
        db.session.rollback()

def get_or_create_supplier(phone_number, value):
    """Busca ou cria um fornecedor baseado no número de telefone"""
    try:
        # Normaliza número de telefone
        clean_number = re.sub(r'\D', '', phone_number)
        
        # Busca fornecedor existente
        supplier = Supplier.query.filter_by(whatsapp_number=clean_number).first()
        
        if supplier:
            return supplier
        
        # Extrai nome do contato se disponível
        contacts = value.get('contacts', [])
        contact_name = 'Fornecedor'
        
        for contact in contacts:
            if contact.get('wa_id') == phone_number:
                profile = contact.get('profile', {})
                contact_name = profile.get('name', f'Fornecedor {clean_number[-4:]}')
                break
        
        # Cria novo fornecedor
        supplier = Supplier(
            name=contact_name,
            whatsapp_number=clean_number,
            contact_info={'phone': clean_number},
            is_verified=False
        )
        
        db.session.add(supplier)
        db.session.commit()
        
        return supplier
        
    except Exception as e:
        print(f"Erro ao criar fornecedor: {str(e)}")
        db.session.rollback()
        return None

def extract_products_from_message(text, supplier_id, message_id):
    """Extrai produtos de uma mensagem de texto"""
    try:
        products_count = 0
        
        # Padrões para extrair produtos e preços
        # Exemplo: "iPhone 15 - R$ 4.500,00"
        # Exemplo: "Samsung Galaxy S24 R$3500"
        # Exemplo: "MacBook Pro M3 - 15.999,99"
        
        patterns = [
            r'(.+?)\s*[-–]\s*R?\$?\s*([\d.,]+)',  # Produto - R$ preço
            r'(.+?)\s+R?\$\s*([\d.,]+)',          # Produto R$ preço
            r'(.+?)\s+([\d.,]+)',                 # Produto preço (sem R$)
        ]
        
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 10:  # Ignora linhas muito curtas
                continue
            
            for pattern in patterns:
                matches = re.findall(pattern, line, re.IGNORECASE)
                
                for match in matches:
                    product_name = match[0].strip()
                    price_str = match[1].strip()
                    
                    # Valida nome do produto
                    if len(product_name) < 3 or len(product_name) > 200:
                        continue
                    
                    # Converte preço
                    try:
                        # Remove pontos de milhares e substitui vírgula por ponto
                        price_clean = price_str.replace('.', '').replace(',', '.')
                        price = float(price_clean)
                        
                        if price < 1 or price > 1000000:  # Validação de preço razoável
                            continue
                            
                    except ValueError:
                        continue
                    
                    # Extrai categoria e marca (básico)
                    category = extract_category(product_name)
                    brand = extract_brand(product_name)
                    
                    # Cria produto
                    product = Product(
                        supplier_id=supplier_id,
                        name=product_name,
                        price=price,
                        category=category,
                        brand=brand,
                        availability=True,
                        whatsapp_message_id=message_id
                    )
                    
                    db.session.add(product)
                    products_count += 1
                    
                    break  # Para no primeiro padrão que funcionar para esta linha
        
        db.session.commit()
        return products_count
        
    except Exception as e:
        print(f"Erro ao extrair produtos: {str(e)}")
        db.session.rollback()
        return 0

def extract_category(product_name):
    """Extrai categoria do produto baseado no nome"""
    name_lower = product_name.lower()
    
    categories = {
        'smartphones': ['iphone', 'galaxy', 'smartphone', 'celular', 'phone'],
        'notebooks': ['macbook', 'notebook', 'laptop', 'thinkpad', 'ideapad'],
        'tablets': ['ipad', 'tablet', 'tab'],
        'games': ['playstation', 'xbox', 'nintendo', 'ps5', 'ps4'],
        'acessórios': ['fone', 'headphone', 'carregador', 'cabo', 'capa', 'película'],
        'tv': ['tv', 'televisão', 'smart tv'],
        'áudio': ['speaker', 'caixa de som', 'soundbar', 'airpods']
    }
    
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in name_lower:
                return category.title()
    
    return 'Eletrônicos'

def extract_brand(product_name):
    """Extrai marca do produto baseado no nome"""
    name_lower = product_name.lower()
    
    brands = [
        'apple', 'samsung', 'xiaomi', 'motorola', 'lg', 'sony', 'dell', 
        'hp', 'lenovo', 'asus', 'acer', 'microsoft', 'nintendo', 'jbl',
        'bose', 'beats', 'huawei', 'oneplus', 'realme', 'oppo'
    ]
    
    for brand in brands:
        if brand in name_lower:
            return brand.title()
    
    return None

@whatsapp_bp.route('/suppliers', methods=['GET'])
def get_suppliers():
    """Lista fornecedores cadastrados"""
    try:
        suppliers = Supplier.query.all()
        return jsonify({
            'suppliers': [supplier.to_dict() for supplier in suppliers]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@whatsapp_bp.route('/suppliers/<supplier_id>/verify', methods=['POST'])
def verify_supplier(supplier_id):
    """Verifica um fornecedor (apenas admin)"""
    try:
        supplier = Supplier.query.get(supplier_id)
        
        if not supplier:
            return jsonify({'error': 'Fornecedor não encontrado'}), 404
        
        supplier.is_verified = True
        db.session.commit()
        
        return jsonify({
            'message': 'Fornecedor verificado com sucesso',
            'supplier': supplier.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro interno do servidor'}), 500

@whatsapp_bp.route('/messages', methods=['GET'])
def get_messages():
    """Lista mensagens recebidas do WhatsApp"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        messages = WhatsappMessage.query.order_by(
            WhatsappMessage.received_at.desc()
        ).paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'messages': [message.to_dict() for message in messages.items],
            'total': messages.total,
            'pages': messages.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

