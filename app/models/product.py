from datetime import datetime

from app import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    kind = db.Column(db.String(20), nullable=False)  # 'vegetable' or 'fruit'

    products = db.relationship("Product", backref="category", lazy=True)


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    stock_kg = db.Column(db.Float, default=0.0, nullable=False)
    image_url = db.Column(db.String(500))
    description = db.Column(db.Text)
    rating = db.Column(db.Float, default=4.0)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def in_stock(self) -> bool:
        return self.stock_kg > 0

    @property
    def stock_status(self) -> str:
        if self.stock_kg <= 0:
            return "out"
        if self.stock_kg < 10:
            return "low"
        return "ok"
