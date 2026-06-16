import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from typing import List
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import DateTime, Integer, String, Float, ForeignKey, Table, Column
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from flask_marshmallow import Marshmallow
from marshmallow import fields
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
    
app = Flask(__name__)

load_dotenv()

app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+mysqlconnector://root:{os.getenv('DB_PASSWORD')}@localhost/ecommerce_api"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key'  # Change this in production!
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)

ma = Marshmallow(app)
jwt = JWTManager(app)

class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    
    orders: Mapped[List["Order"]] = relationship(back_populates="user")
    
order_product = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True)
)

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    
    orders: Mapped[List["Order"]] = relationship(
        secondary=order_product,
        back_populates="products"
    )

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    
    user: Mapped["User"] = relationship(back_populates="orders")
    
    products: Mapped[List["Product"]] = relationship(
        secondary=order_product,
        back_populates="orders"
    )
    
class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User

class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        
class OrderSchema(ma.SQLAlchemyAutoSchema):
    id = fields.Integer(dump_only=True)
    order_date = fields.DateTime(required=True)
    user_id = fields.Integer(dump_only=True)
    
    class Meta:
        model = Order
        include_fk = True
        
user_schema = UserSchema()
users_schema = UserSchema(many=True)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)
    
with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return jsonify({
        "message": "E-commerce API is running!"
    })
    
@app.route("/users", methods=["GET"])
def get_users():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    
    pagination = db.paginate(
        db.select(User),
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        "users": users_schema.dump(pagination.items),
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
    })

@app.route("/users", methods=["POST"])
def add_user():
    try:
        user_data = user_schema.load(request.json)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
    new_user = User(
        name=user_data["name"],
        address=user_data["address"],
        email=user_data["email"]
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return user_schema.jsonify(new_user), 201

@app.route("/users/<int:id>", methods=["GET"])
def get_user(id):
    user = db.session.get(User, id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    return user_schema.jsonify(user)

@app.route("/users/<int:id>", methods=["PUT"])
def update_user(id):
    user = db.session.get(User, id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    user_data = user_schema.load(request.json)
    
    user.name = user_data["name"]
    user.address = user_data["address"]
    user.email = user_data["email"]
    
    db.session.commit()
    
    return user_schema.jsonify(user)

@app.route("/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    user = db.session.get(User, id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({"message": "User deleted successfully"})

@app.route("/products", methods=["GET"])
def get_products():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    
    pagination = db.paginate(
        db.select(Product),
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        "products": products_schema.dump(pagination.items),
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": pagination.page
    })

@app.route("/products", methods=["POST"])
def add_product():
    try:
        product_data = product_schema.load(request.json)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
    new_product = Product(
        product_name=product_data["product_name"],
        price=product_data["price"]
    )
    
    db.session.add(new_product)
    db.session.commit()
    
    return product_schema.jsonify(new_product), 201

@app.route("/products/<int:id>", methods=["GET"])
def get_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    return product_schema.jsonify(product)

@app.route("/products/<int:id>", methods=["PUT"])
def update_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    product_data = product_schema.load(request.json)
    
    product.product_name = product_data["product_name"]
    product.price = product_data["price"]
    
    db.session.commit()
    
    return product_schema.jsonify(product)

@app.route("/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    db.session.delete(product)
    db.session.commit()
    
    return jsonify({"message": "Product deleted successfully"})

@app.route("/orders", methods=["POST"])
def create_order():
    order_data = order_schema.load(request.json)
    
    new_order = Order(
        order_date=order_data["order_date"],
        user_id=order_data["user_id"]
    )
    
    db.session.add(new_order)
    db.session.commit()
    
    return order_schema.jsonify(new_order), 201

@app.route("/orders/<int:order_id>/add_product/<int:product_id>", methods=["PUT"])
def add_product_to_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)
    
    if not order:
        return jsonify({"error": "Order not found"}), 404
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    if product in order.products:
        return jsonify({"error": "Product already in order"}), 400
    
    order.products.append(product)
    db.session.commit()
    
    return jsonify({"message": "Product added to order successfully"})

@app.route("/orders/<int:order_id>/remove_product/<int:product_id>", methods=["DELETE"])
def remove_product_from_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)
    
    if not order:
        return jsonify({"error": "Order not found"}), 404
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    if product not in order.products:
        return jsonify({"error": "Product not in order"}), 400
    
    order.products.remove(product)
    db.session.commit()
    
    return jsonify({"message": "Product removed from order successfully"})

@app.route("/orders/user/<int:user_id>", methods=["GET"])
def get_orders_by_user(user_id):
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    
    pagination = db.paginate(
        db.select(Order).where(Order.user_id == user_id),
        page=page,
        per_page=per_page
    )

    return jsonify({
        "orders": orders_schema.dump(pagination.items),
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
    })

@app.route("/orders/<int:order_id>/products", methods=["GET"])
def get_products_in_order(order_id):
    order = db.session.get(Order, order_id)

    if not order:
        return jsonify({"error": "Order not found"}), 404

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    
    products_query = (
        db.select(Product)
        .join(order_product)
        .where(order_product.c.order_id == order_id)
    )

    pagination = db.paginate(
        products_query,
        page=page,
        per_page=per_page
    )

    return jsonify({
        "products": products_schema.dump(pagination.items),
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
    })

@app.route("/orders", methods=["GET"])
def get_orders():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    
    pagination = db.paginate(
        db.select(Order),
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        "orders": orders_schema.dump(pagination.items),
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
    })

@app.route("/orders/<int:id>", methods=["GET"])
def get_order(id):
    order = db.session.get(Order, id)
    
    if not order:
        return jsonify({"error": "Order not found"}), 404
    
    return order_schema.jsonify(order)

@app.route("/orders/<int:id>", methods=["DELETE"])
def delete_order(id):
    order = db.session.get(Order, id)
    
    if not order:
        return jsonify({"error": "Order not found"}), 404
    
    db.session.delete(order)
    db.session.commit()
    
    return jsonify({"message": "Order deleted successfully"})

@app.route("/login", methods=["POST"])
def login():
    login_data = request.json
    
    email = login_data.get("email")
    
    user = db.session.execute(
        db.select(User).where(User.email == email)
    ).scalar_one_or_none()
    
    if not user:
        return jsonify({"error": "Invalid email"}), 401
    
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        "message": "Login successful",
        "access_token": access_token
    })

if __name__ == "__main__":
    app.run(debug=True, port=5001)