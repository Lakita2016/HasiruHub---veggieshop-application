from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash
from flask_login import current_user

from app import db
from app.models.cart import CartItem
from app.models.product import Product
from app.utils.decorators import customer_required
from app.utils.helpers import compute_delivery

cart_bp = Blueprint("cart", __name__)


def _user_cart_items():
    return CartItem.query.filter_by(user_id=current_user.id).all()


def _cart_totals(items):
    subtotal = round(sum(i.line_total for i in items), 2)
    delivery = compute_delivery(subtotal) if items else 0.0
    grand = round(subtotal + delivery, 2)
    return subtotal, delivery, grand


@cart_bp.route("/cart")
@customer_required
def view_cart():
    items = _user_cart_items()
    subtotal, delivery, grand = _cart_totals(items)
    return render_template(
        "cart/cart.html",
        items=items,
        subtotal=subtotal,
        delivery=delivery,
        grand=grand,
    )


@cart_bp.route("/cart/add", methods=["POST"])
@customer_required
def add_to_cart():
    product_id = int(request.form.get("product_id") or request.json.get("product_id"))
    qty = float(request.form.get("quantity") or request.json.get("quantity") or 1)
    qty = max(0.25, min(qty, 50))

    product = Product.query.get_or_404(product_id)
    if product.stock_kg <= 0:
        return _resp({"ok": False, "message": "Out of stock."}, 400)
    if qty > product.stock_kg:
        return _resp(
            {"ok": False, "message": f"Only {product.stock_kg} kg available."}, 400
        )

    item = CartItem.query.filter_by(
        user_id=current_user.id, product_id=product_id
    ).first()
    if item:
        new_qty = item.quantity_kg + qty
        if new_qty > product.stock_kg:
            new_qty = product.stock_kg
        item.quantity_kg = new_qty
    else:
        item = CartItem(
            user_id=current_user.id, product_id=product_id, quantity_kg=qty
        )
        db.session.add(item)
    db.session.commit()

    count = CartItem.query.filter_by(user_id=current_user.id).count()
    return _resp({"ok": True, "message": "Added to cart.", "cart_count": count})


@cart_bp.route("/cart/update", methods=["POST"])
@customer_required
def update_qty():
    data = request.get_json(silent=True) or request.form
    item_id = int(data.get("item_id"))
    qty = float(data.get("quantity"))

    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    qty = max(0.25, min(qty, 50, item.product.stock_kg))
    item.quantity_kg = qty
    db.session.commit()

    items = _user_cart_items()
    subtotal, delivery, grand = _cart_totals(items)
    return jsonify({
        "ok": True,
        "line_total": item.line_total,
        "subtotal": subtotal,
        "delivery": delivery,
        "grand": grand,
        "quantity": item.quantity_kg,
    })


@cart_bp.route("/cart/remove/<int:item_id>", methods=["POST"])
@customer_required
def remove_item(item_id):
    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    if request.is_json or request.headers.get("X-Requested-With") == "fetch":
        items = _user_cart_items()
        subtotal, delivery, grand = _cart_totals(items)
        return jsonify({"ok": True, "subtotal": subtotal, "delivery": delivery,
                        "grand": grand, "empty": len(items) == 0})
    flash("Removed from cart.", "info")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/cart/clear", methods=["POST"])
@customer_required
def clear():
    CartItem.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    return redirect(url_for("cart.view_cart"))


def _resp(payload, code=200):
    if request.is_json or request.headers.get("X-Requested-With") == "fetch":
        return jsonify(payload), code
    flash(payload.get("message", ""),
          "success" if payload.get("ok") else "danger")
    return redirect(request.referrer or url_for("shop.dashboard"))
