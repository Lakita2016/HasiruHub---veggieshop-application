from flask import Blueprint, render_template, request, jsonify, abort
from sqlalchemy import or_

from app import db
from app.models.product import Category, Product
from app.utils.decorators import customer_required

shop_bp = Blueprint("shop", __name__)


@shop_bp.route("/home")
def home():
    """Public landing — banners and a teaser of products."""
    featured = (
        Product.query.filter_by(is_active=True)
        .order_by(Product.rating.desc())
        .limit(8)
        .all()
    )
    categories = Category.query.all()
    return render_template("shop/home.html", featured=featured, categories=categories)


@shop_bp.route("/shop")
@customer_required
def dashboard():
    q = request.args.get("q", "").strip()
    kind = request.args.get("kind", "")           # vegetable | fruit | ''
    cat_slug = request.args.get("category", "")
    sort = request.args.get("sort", "popular")    # popular | price_low | price_high | rating

    query = Product.query.filter_by(is_active=True)
    if kind in ("vegetable", "fruit"):
        query = query.join(Category).filter(Category.kind == kind)
    if cat_slug:
        query = query.join(Category).filter(Category.slug == cat_slug)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Product.name.ilike(like), Product.description.ilike(like))
        )

    if sort == "price_low":
        query = query.order_by(Product.price_per_kg.asc())
    elif sort == "price_high":
        query = query.order_by(Product.price_per_kg.desc())
    elif sort == "rating":
        query = query.order_by(Product.rating.desc())
    else:
        query = query.order_by(Product.rating.desc(), Product.id.desc())

    products = query.all()
    categories = Category.query.all()

    return render_template(
        "shop/dashboard.html",
        products=products,
        categories=categories,
        q=q,
        kind=kind,
        cat_slug=cat_slug,
        sort=sort,
    )


@shop_bp.route("/product/<slug>")
@customer_required
def product_detail(slug):
    product = Product.query.filter_by(slug=slug, is_active=True).first()
    if not product:
        abort(404)
    related = (
        Product.query.filter(
            Product.category_id == product.category_id,
            Product.id != product.id,
            Product.is_active.is_(True),
        )
        .limit(4)
        .all()
    )
    return render_template("shop/product.html", product=product, related=related)
