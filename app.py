import json
import os

from flask import Flask, jsonify, request, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__, static_folder="static")
CORS(app)

# Configure these environment variables before starting the app.
# Example MySQL URL:
# mysql+pymysql://root:your_password@localhost:3306/northstar_shop
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost:3306/northstar_shop"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 280,
}

db = SQLAlchemy(app)


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    price = db.Column(db.Numeric(10, 2), nullable=False)
    image = db.Column(db.String(500), default="")
    category = db.Column(db.String(80), default="General")
    stock = db.Column(db.Integer, default=20)


class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), nullable=False)
    address = db.Column(db.Text, nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    items_json = db.Column(db.JSON, nullable=False)
    status = db.Column(db.String(40), default="Confirmed")


@app.get("/")
def home():
    return send_from_directory("static", "index.html")


@app.get("/api/products")
def get_products():
    products = Product.query.order_by(Product.id).all()
    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": float(p.price),
            "image": p.image,
            "category": p.category,
            "stock": p.stock,
        }
        for p in products
    ])


@app.get("/api/products/<int:product_id>")
def get_product(product_id):
    p = db.session.get(Product, product_id)
    if p is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify({
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "price": float(p.price),
        "image": p.image,
        "category": p.category,
        "stock": p.stock,
    })


@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    address = str(data.get("address", "")).strip()
    items = data.get("items", [])

    if not name or not email or not address or not isinstance(items, list) or not items:
        return jsonify({"error": "Please provide your name, email, address and cart items."}), 400

    try:
        total = 0
        normalized_items = []

        # Lock rows during checkout so concurrent orders cannot oversell stock.
        for item in items:
            try:
                product_id = int(item["product_id"])
                quantity = int(item["quantity"])
            except (KeyError, TypeError, ValueError):
                return jsonify({"error": "Invalid cart item."}), 400

            if quantity < 1:
                return jsonify({"error": "Quantity must be at least 1."}), 400

            product = Product.query.filter_by(id=product_id).with_for_update().first()
            if product is None or quantity > product.stock:
                db.session.rollback()
                return jsonify({"error": f"Product unavailable or insufficient stock: {product_id}"}), 400

            total += float(product.price) * quantity
            normalized_items.append({
                "product_id": product.id,
                "name": product.name,
                "quantity": quantity,
                "unit_price": float(product.price),
            })
            product.stock -= quantity

        order = Order(
            customer_name=name,
            email=email,
            address=address,
            total=round(total, 2),
            items_json=normalized_items,
            status="Confirmed",
        )
        db.session.add(order)
        db.session.commit()

        return jsonify({
            "message": "Order placed successfully",
            "order_id": order.id,
            "total": float(order.total),
        }), 201

    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error while creating order")
        return jsonify({"error": "A database error occurred. Please try again."}), 500


@app.get("/api/orders/<int:order_id>")
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404
    return jsonify({
        "id": order.id,
        "customer_name": order.customer_name,
        "email": order.email,
        "address": order.address,
        "total": float(order.total),
        "items": order.items_json,
        "status": order.status,
    })


def seed_products():
    if Product.query.count() == 0:
        sample_products = [
            ("Everyday Sneakers", "Comfortable everyday sneakers with a clean look.", 2499, "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700", "Footwear", 15),
            ("Minimal Backpack", "A lightweight backpack for work, college and travel.", 1799, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700", "Accessories", 12),
            ("Wireless Headphones", "Over-ear headphones for music and calls.", 3299, "https://images.unsplash.com/photo-1505751172876-fa1923c5c528?w=700", "Electronics", 10),
            ("Classic Watch", "A timeless watch with a simple dial.", 2199, "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=700", "Accessories", 8),
            ("Ceramic Coffee Mug", "A durable ceramic mug for your daily coffee.", 399, "https://images.unsplash.com/photo-1514228742587-6b1558f97a8a?w=700", "Home", 30),
            ("Cotton T-Shirt", "Soft cotton tee with a relaxed fit.", 799, "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=700", "Clothing", 20),
        ]
        for name, description, price, image, category, stock in sample_products:
            db.session.add(Product(
                name=name,
                description=description,
                price=price,
                image=image,
                category=category,
                stock=stock,
            ))
        db.session.commit()


if __name__ == "__main__":
    # The database must already exist in MySQL. Tables are created automatically.
    with app.app_context():
        db.create_all()
        seed_products()
    app.run(debug=True, port=5000)
