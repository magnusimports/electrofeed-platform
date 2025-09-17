from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class WhatsappMessage(db.Model):
    __tablename__ = 'whatsapp_messages'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    supplier_id = db.Column(db.String(36), db.ForeignKey('suppliers.id'), nullable=False)
    message_content = db.Column(db.Text, nullable=False)
    processed = db.Column(db.Boolean, default=False)
    products_extracted = db.Column(db.Integer, default=0)
    received_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'supplier_id': self.supplier_id,
            'message_content': self.message_content,
            'processed': self.processed,
            'products_extracted': self.products_extracted,
            'received_at': self.received_at.isoformat() if self.received_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None
        }
    
    def __repr__(self):
        return f'<WhatsappMessage {self.id}>'

