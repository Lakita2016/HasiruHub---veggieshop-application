from datetime import datetime, timedelta, date
from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
)
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func, desc

from app import db
from app.models.user import User
from app.models.product import Category, Product
from app.models.order import Order, OrderItem
from app.utils.decorators import admin_required
from app.utils.helpers import save_upload, slugify

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for("admin.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email, is_admin=True).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Admin logged in.", "success")
            return redirect(url_for("admin.dashboard"))
        flash("Invalid admin credentials.", "danger")
    return render_template("admin/login.html")


@admin_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@admin_required
def dashboard():
    total_users = User.query.filter_by(is_admin=False).count()
    total_orders = Order.query.count()
    total_products = Product.query.count()
    revenue = (
        db.session.query(func.coalesce(func.sum(Order.grand_total), 0.0))
        .filter(Order.order_status != "cancelled")
        .scalar()
    )

    today = date.today()
    todays_orders = Order.query.filter(
        func.date(Order.created_at) == today
    ).count()
    todays_revenue = (
        db.session.query(func.coalesce(func.sum(Order.grand_total), 0.0))
        .filter(func.date(Order.created_at) == today,
                Order.order_status != "cancelled")
        .scalar()
    )

    low_stock = (
        Product.query.filter(Product.stock_kg < 10, Product.is_active.is_(True))
        .order_by(Product.stock_kg.asc())
        .limit(10)
        .all()
    )

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()

    # Top selling products (by kg)
    top = (
        db.session.query(
            Product.id,
            Product.name,
            Product.image_url,
            func.sum(OrderItem.quantity_kg).label("sold"),
        )
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.order_status != "cancelled")
        .group_by(Product.id)
        .order_by(desc("sold"))
        .limit(5)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_orders=total_orders,
        total_products=total_products,
        revenue=round(revenue, 2),
        todays_orders=todays_orders,
        todays_revenue=round(todays_revenue, 2),
        low_stock=low_stock,
        recent_orders=recent_orders,
        top=top,
    )


@admin_bp.route("/analytics/sales-data")
@admin_required
def sales_data():
    """Return last-7-day sales for the dashboard chart."""
    today = date.today()
    start = today - timedelta(days=6)
    rows = (
        db.session.query(
            func.date(Order.created_at).label("d"),
            func.coalesce(func.sum(Order.grand_total), 0.0).label("rev"),
            func.count(Order.id).label("cnt"),
        )
        .filter(
            func.date(Order.created_at) >= start,
            Order.order_status != "cancelled",
        )
        .group_by("d")
        .all()
    )
    by_day = {r.d.isoformat(): (float(r.rev), int(r.cnt)) for r in rows}

    labels, revenue, counts = [], [], []
    for i in range(7):
        d = (start + timedelta(days=i)).isoformat()
        labels.append(d)
        rev, cnt = by_day.get(d, (0.0, 0))
        revenue.append(rev)
        counts.append(cnt)
    return jsonify({"labels": labels, "revenue": revenue, "orders": counts})


@admin_bp.route("/analytics/top-products")
@admin_required
def top_products_data():
    rows = (
        db.session.query(
            Product.name,
            func.sum(OrderItem.quantity_kg).label("sold"),
        )
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.order_status != "cancelled")
        .group_by(Product.id)
        .order_by(desc("sold"))
        .limit(8)
        .all()
    )
    return jsonify({
        "labels": [r.name for r in rows],
        "values": [float(r.sold) for r in rows],
    })


# ---------------- Products ----------------

@admin_bp.route("/products")
@admin_required
def products():
    q = request.args.get("q", "").strip()
    query = Product.query
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    items = query.order_by(Product.id.desc()).all()
    categories = Category.query.all()
    return render_template("admin/products.html", items=items, categories=categories, q=q)


@admin_bp.route("/products/new", methods=["GET", "POST"])
@admin_required
def product_new():
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST":
        return _save_product(None)
    return render_template("admin/product_form.html", item=None, categories=categories)


@admin_bp.route("/products/<int:pid>/edit", methods=["GET", "POST"])
@admin_required
def product_edit(pid):
    item = Product.query.get_or_404(pid)
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST":
        return _save_product(item)
    return render_template("admin/product_form.html", item=item, categories=categories)


def _save_product(item):
    name = request.form.get("name", "").strip()
    category_id = request.form.get("category_id")
    price = request.form.get("price_per_kg")
    stock = request.form.get("stock_kg")
    description = request.form.get("description", "").strip()
    rating = request.form.get("rating") or 4.0
    image_url = request.form.get("image_url", "").strip()
    is_active = bool(request.form.get("is_active"))

    if not (name and category_id and price and stock):
        flash("Name, category, price and stock are required.", "danger")
        return redirect(request.url)

    upload = request.files.get("image_file")
    if upload and upload.filename:
        saved = save_upload(upload)
        if saved:
            image_url = saved

    if item is None:
        slug = slugify(name)
        # ensure unique slug
        i = 2
        base = slug
        while Product.query.filter_by(slug=slug).first():
            slug = f"{base}-{i}"
            i += 1
        item = Product(name=name, slug=slug)
        db.session.add(item)

    item.name = name
    item.category_id = int(category_id)
    item.price_per_kg = float(price)
    item.stock_kg = float(stock)
    item.description = description
    item.rating = float(rating)
    if image_url:
        item.image_url = image_url
    item.is_active = is_active

    db.session.commit()
    flash("Product saved.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/products/<int:pid>/delete", methods=["POST"])
@admin_required
def product_delete(pid):
    item = Product.query.get_or_404(pid)
    item.is_active = False  # soft-delete to preserve order history
    db.session.commit()
    flash("Product hidden from store.", "info")
    return redirect(url_for("admin.products"))


# ---------------- Categories ----------------

@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        kind = request.form.get("kind", "vegetable")
        if name and kind in ("vegetable", "fruit"):
            slug = slugify(name)
            if not Category.query.filter_by(slug=slug).first():
                db.session.add(Category(name=name, slug=slug, kind=kind))
                db.session.commit()
                flash("Category added.", "success")
            else:
                flash("Category already exists.", "warning")
        return redirect(url_for("admin.categories"))
    items = Category.query.order_by(Category.kind, Category.name).all()
    return render_template("admin/categories.html", items=items)


@admin_bp.route("/categories/<int:cid>/delete", methods=["POST"])
@admin_required
def category_delete(cid):
    cat = Category.query.get_or_404(cid)
    if cat.products:
        flash("Cannot delete a category that has products.", "danger")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Category deleted.", "info")
    return redirect(url_for("admin.categories"))


# ---------------- Orders ----------------

@admin_bp.route("/orders")
@admin_required
def orders():
    status = request.args.get("status", "")
    query = Order.query
    if status:
        query = query.filter_by(order_status=status)
    items = query.order_by(Order.created_at.desc()).all()
    return render_template("admin/orders.html", items=items, status=status)


@admin_bp.route("/orders/<int:oid>")
@admin_required
def order_detail(oid):
    order = Order.query.get_or_404(oid)
    return render_template("admin/order_detail.html", order=order)


@admin_bp.route("/orders/<int:oid>/status", methods=["POST"])
@admin_required
def order_status(oid):
    order = Order.query.get_or_404(oid)
    new_status = request.form.get("status")
    if new_status not in ("pending", "packed", "shipped", "delivered", "cancelled"):
        flash("Invalid status.", "danger")
    else:
        order.order_status = new_status
        if new_status == "delivered" and order.payment_method == "cod":
            order.payment_status = "paid"
        db.session.commit()
        flash(f"Order #{order.id} marked as {new_status}.", "success")
    return redirect(url_for("admin.order_detail", oid=oid))


# ---------------- Users ----------------

@admin_bp.route("/users")
@admin_required
def users():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(is_admin=False)
    if q:
        like = f"%{q}%"
        query = query.filter((User.name.ilike(like)) | (User.email.ilike(like)))
    items = query.order_by(User.created_at.desc()).all()
    # Order count per user
    order_counts = dict(
        db.session.query(Order.user_id, func.count(Order.id))
        .group_by(Order.user_id)
        .all()
    )
    return render_template("admin/users.html", items=items, q=q,
                           order_counts=order_counts)
