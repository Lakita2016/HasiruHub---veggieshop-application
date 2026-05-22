from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, abort
)
from flask_login import current_user

from app import db
from app.models.cart import CartItem
from app.models.order import Address, Order, OrderItem
from app.utils.decorators import customer_required
from app.utils.helpers import compute_delivery
from app.utils.validators import valid_phone

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/checkout", methods=["GET", "POST"])
@customer_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("shop.dashboard"))

    # Re-validate stock
    for item in items:
        if item.quantity_kg > item.product.stock_kg:
            flash(
                f"Only {item.product.stock_kg} kg of {item.product.name} available. "
                "Please update your cart.",
                "danger",
            )
            return redirect(url_for("cart.view_cart"))

    subtotal = round(sum(i.line_total for i in items), 2)
    delivery = compute_delivery(subtotal)
    grand = round(subtotal + delivery, 2)
    addresses = Address.query.filter_by(user_id=current_user.id).order_by(
        Address.is_default.desc(), Address.id.desc()
    ).all()

    if request.method == "POST":
        # Either pick a saved address or fill a new one
        address_id = request.form.get("address_id")
        payment_method = request.form.get("payment_method", "cod")

        if payment_method not in ("cod", "online"):
            flash("Choose a valid payment method.", "danger")
            return redirect(url_for("orders.checkout"))

        if address_id:
            address = Address.query.filter_by(
                id=int(address_id), user_id=current_user.id
            ).first()
            if not address:
                flash("Selected address not found.", "danger")
                return redirect(url_for("orders.checkout"))
        else:
            full_name = request.form.get("full_name", "").strip()
            phone = request.form.get("phone", "").strip()
            line1 = request.form.get("line1", "").strip()
            line2 = request.form.get("line2", "").strip()
            city = request.form.get("city", "").strip()
            state = request.form.get("state", "").strip()
            pincode = request.form.get("pincode", "").strip()

            errs = []
            if not full_name:
                errs.append("Full name required.")
            if not valid_phone(phone):
                errs.append("Valid 10-digit phone required.")
            if not line1:
                errs.append("Address line 1 required.")
            if not city:
                errs.append("City required.")
            if not state:
                errs.append("State required.")
            if not pincode or len(pincode) < 5:
                errs.append("Valid pincode required.")
            if errs:
                for e in errs:
                    flash(e, "danger")
                return redirect(url_for("orders.checkout"))

            address = Address(
                user_id=current_user.id,
                full_name=full_name,
                phone=phone,
                line1=line1,
                line2=line2,
                city=city,
                state=state,
                pincode=pincode,
                is_default=not Address.query.filter_by(
                    user_id=current_user.id
                ).first(),
            )
            db.session.add(address)
            db.session.flush()  # get address.id

        # Create order
        order = Order(
            user_id=current_user.id,
            address_id=address.id,
            subtotal=subtotal,
            delivery_charge=delivery,
            grand_total=grand,
            payment_method=payment_method,
            payment_status="paid" if payment_method == "online" else "pending",
            order_status="pending",
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            oi = OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                name_snapshot=item.product.name,
                price_snapshot=item.product.price_per_kg,
                quantity_kg=item.quantity_kg,
                line_total=item.line_total,
            )
            db.session.add(oi)
            # decrement stock
            item.product.stock_kg = max(0.0, item.product.stock_kg - item.quantity_kg)

        # Clear cart
        for item in items:
            db.session.delete(item)

        db.session.commit()
        flash("Order placed successfully!", "success")
        return redirect(url_for("orders.success", order_id=order.id))

    return render_template(
        "cart/checkout.html",
        items=items,
        subtotal=subtotal,
        delivery=delivery,
        grand=grand,
        addresses=addresses,
    )


@orders_bp.route("/orders/success/<int:order_id>")
@customer_required
def success(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("orders/success.html", order=order)


@orders_bp.route("/orders")
@customer_required
def my_orders():
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("orders/orders.html", orders=orders)


@orders_bp.route("/orders/<int:order_id>")
@customer_required
def order_detail(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("orders/invoice.html", order=order)


@orders_bp.route("/orders/<int:order_id>/cancel", methods=["POST"])
@customer_required
def cancel_order(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    if order.order_status in ("delivered", "cancelled"):
        flash("This order can no longer be cancelled.", "warning")
    else:
        order.order_status = "cancelled"
        db.session.commit()
        flash("Order cancelled.", "info")
    return redirect(url_for("orders.order_detail", order_id=order.id))
