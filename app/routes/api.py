"""Lightweight JSON API for the frontend (instant search etc.)."""
from flask import Blueprint, jsonify, request
from sqlalchemy import or_

from app.models.product import Product, Category

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if len(q) < 1:
        return jsonify({"results": []})
    like = f"%{q}%"
    items = (
        Product.query.filter(Product.is_active.is_(True))
        .filter(or_(Product.name.ilike(like), Product.description.ilike(like)))
        .limit(8)
        .all()
    )
    return jsonify({
        "results": [
            {
                "id": p.id,
                "name": p.name,
                "slug": p.slug,
                "price": p.price_per_kg,
                "image": p.image_url,
                "stock": p.stock_kg,
            }
            for p in items
        ]
    })


@api_bp.route("/categories")
def categories():
    items = Category.query.all()
    return jsonify({
        "categories": [
            {"id": c.id, "name": c.name, "slug": c.slug, "kind": c.kind}
            for c in items
        ]
    })
