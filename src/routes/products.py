from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import desc, or_
from datetime import datetime, timedelta

from src.models.product import Product
from src.models.supplier import Supplier
from src.middleware.auth_middleware import subscription_required

products_bp = Blueprint('products', __name__)

@products_bp.route('/', methods=['GET'])
@jwt_required()
@subscription_required
def get_products():
    """Lista produtos com filtros e paginação"""
    try:
        # Parâmetros de consulta
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '')
        category = request.args.get('category', '')
        brand = request.args.get('brand', '')
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        supplier_id = request.args.get('supplier_id', '')
        verified_only = request.args.get('verified_only', 'false').lower() == 'true'
        
        # Query base
        query = Product.query.join(Supplier)
        
        # Filtros
        if search:
            search_filter = or_(
                Product.name.ilike(f'%{search}%'),
                Product.brand.ilike(f'%{search}%'),
                Product.description.ilike(f'%{search}%'),
                Supplier.name.ilike(f'%{search}%')
            )
            query = query.filter(search_filter)
        
        if category:
            query = query.filter(Product.category.ilike(f'%{category}%'))
        
        if brand:
            query = query.filter(Product.brand.ilike(f'%{brand}%'))
        
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        
        if supplier_id:
            query = query.filter(Product.supplier_id == supplier_id)
        
        if verified_only:
            query = query.filter(Supplier.is_verified == True)
        
        # Apenas produtos disponíveis
        query = query.filter(Product.availability == True)
        
        # Ordenação por data de criação (mais recentes primeiro)
        query = query.order_by(desc(Product.created_at))
        
        # Paginação
        products = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'products': [product.to_dict() for product in products.items],
            'total': products.total,
            'pages': products.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@products_bp.route('/<product_id>', methods=['GET'])
@jwt_required()
@subscription_required
def get_product(product_id):
    """Obtém detalhes de um produto específico"""
    try:
        product = Product.query.get(product_id)
        
        if not product:
            return jsonify({'error': 'Produto não encontrado'}), 404
        
        return jsonify({
            'product': product.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@products_bp.route('/categories', methods=['GET'])
@jwt_required()
@subscription_required
def get_categories():
    """Lista categorias disponíveis"""
    try:
        # Busca categorias únicas dos produtos
        categories = Product.query.with_entities(Product.category).distinct().all()
        category_list = [cat[0] for cat in categories if cat[0]]
        
        return jsonify({
            'categories': sorted(category_list)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@products_bp.route('/brands', methods=['GET'])
@jwt_required()
@subscription_required
def get_brands():
    """Lista marcas disponíveis"""
    try:
        # Busca marcas únicas dos produtos
        brands = Product.query.with_entities(Product.brand).distinct().all()
        brand_list = [brand[0] for brand in brands if brand[0]]
        
        return jsonify({
            'brands': sorted(brand_list)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@products_bp.route('/stats', methods=['GET'])
@jwt_required()
@subscription_required
def get_stats():
    """Obtém estatísticas dos produtos"""
    try:
        # Data de hoje
        today = datetime.utcnow().date()
        yesterday = today - timedelta(days=1)
        
        # Estatísticas gerais
        total_products = Product.query.filter(Product.availability == True).count()
        products_today = Product.query.filter(
            Product.created_at >= today,
            Product.availability == True
        ).count()
        
        # Preços
        price_stats = Product.query.filter(Product.availability == True).with_entities(
            Product.price
        ).all()
        
        prices = [p[0] for p in price_stats if p[0]]
        min_price = min(prices) if prices else 0
        max_price = max(prices) if prices else 0
        avg_price = sum(prices) / len(prices) if prices else 0
        
        # Fornecedores únicos
        unique_suppliers = Product.query.join(Supplier).with_entities(
            Supplier.id
        ).distinct().count()
        
        # Produtos por categoria
        category_stats = Product.query.filter(Product.availability == True).with_entities(
            Product.category
        ).all()
        
        category_counts = {}
        for cat in category_stats:
            if cat[0]:
                category_counts[cat[0]] = category_counts.get(cat[0], 0) + 1
        
        return jsonify({
            'total_products': total_products,
            'products_today': products_today,
            'min_price': float(min_price),
            'max_price': float(max_price),
            'avg_price': float(avg_price),
            'unique_suppliers': unique_suppliers,
            'categories': category_counts
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@products_bp.route('/recent', methods=['GET'])
@jwt_required()
@subscription_required
def get_recent_products():
    """Lista produtos mais recentes"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        products = Product.query.filter(
            Product.availability == True
        ).order_by(
            desc(Product.created_at)
        ).limit(limit).all()
        
        return jsonify({
            'products': [product.to_dict() for product in products]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

@products_bp.route('/search', methods=['POST'])
@jwt_required()
@subscription_required
def search_products():
    """Busca avançada de produtos"""
    try:
        data = request.get_json()
        
        query_text = data.get('query', '')
        filters = data.get('filters', {})
        sort_by = data.get('sort_by', 'created_at')
        sort_order = data.get('sort_order', 'desc')
        page = data.get('page', 1)
        per_page = data.get('per_page', 20)
        
        # Query base
        query = Product.query.join(Supplier)
        
        # Busca por texto
        if query_text:
            search_filter = or_(
                Product.name.ilike(f'%{query_text}%'),
                Product.brand.ilike(f'%{query_text}%'),
                Product.description.ilike(f'%{query_text}%'),
                Supplier.name.ilike(f'%{query_text}%')
            )
            query = query.filter(search_filter)
        
        # Aplicar filtros
        if filters.get('categories'):
            query = query.filter(Product.category.in_(filters['categories']))
        
        if filters.get('brands'):
            query = query.filter(Product.brand.in_(filters['brands']))
        
        if filters.get('price_range'):
            min_price = filters['price_range'].get('min')
            max_price = filters['price_range'].get('max')
            if min_price is not None:
                query = query.filter(Product.price >= min_price)
            if max_price is not None:
                query = query.filter(Product.price <= max_price)
        
        if filters.get('verified_suppliers_only'):
            query = query.filter(Supplier.is_verified == True)
        
        # Apenas produtos disponíveis
        query = query.filter(Product.availability == True)
        
        # Ordenação
        if sort_by == 'price':
            order_field = Product.price
        elif sort_by == 'name':
            order_field = Product.name
        else:
            order_field = Product.created_at
        
        if sort_order == 'desc':
            query = query.order_by(desc(order_field))
        else:
            query = query.order_by(order_field)
        
        # Paginação
        products = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'products': [product.to_dict() for product in products.items],
            'total': products.total,
            'pages': products.pages,
            'current_page': page,
            'query': query_text,
            'filters_applied': filters
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Erro interno do servidor'}), 500

