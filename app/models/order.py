from datetime import datetime

from app import db


class Address(db.Model):
    __tablename__ = "addresses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    line1 = db.Column(db.String(200), nullable=False)
    line2 = db.Column(db.String(200))
    city = db.Column(db.String(80), nullable=False)
    state = db.Column(db.String(80), nullable=False)
    pincode = db.Column(db.String(15), nullable=False)
    is_default = db.Column(db.Boolean, default=False)

    def one_line(self):
        parts = [self.line1, self.line2, self.city, self.state, self.pincode]
        return ", ".join([p for p in parts if p])


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    address_id = db.Column(db.Integer, db.ForeignKey("addresses.id"))

    subtotal = db.Column(db.Float, nullable=False)
    delivery_charge = db.Column(db.Float, default=0.0)
    grand_total = db.Column(db.Float, nullable=False)

    payment_method = db.Column(db.String(20), nullable=False)  # cod | online
    payment_status = db.Column(db.String(20), default="pending")  # pending | paid
    order_status = db.Column(db.String(20), default="pending")
    # pending | packed | shipped | delivered | cancelled

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    address = db.relationship("Address", lazy="joined")
    items = db.relationship(
        "OrderItem", backref="order", cascade="all, delete-orphan", lazy="joined"
    )

    STATUS_FLOW = ["pending", "packed", "shipped", "delivered"]

    @property
    def status_index(self) -> int:
        try:
            return self.STATUS_FLOW.index(self.order_status)
        except ValueError:
            return -1

    @property
    def total_items(self) -> int:
        return len(self.items)


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    name_snapshot = db.Column(db.String(150), nullable=False)
    price_snapshot = db.Column(db.Float, nullable=False)
    quantity_kg = db.Column(db.Float, nullable=False)
    line_total = db.Column(db.Float, nullable=False)

    product = db.relationship("Product", lazy="joined")
