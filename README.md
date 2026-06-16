# E-Commerce API

A RESTful e-commerce API built with Python, Flask, SQLAlchemy, Marshmallow, & MySQL.

This project manages Users, Products, and Orders, including relationships between them, and supports full CRUD functionality, pagination and JWT authentication.

---

## Features

### User Management
- Create a user
- Retrieve all users
- Retrieve a user by ID
- Update a user
- Delete a user

### Product Management
- Create a product
- Retrieve all products
- Retrieve a product by ID
- Update a product
- Delete a product

## Order Management
- Create an order
- Retrieve all orders
- Retrieve an order by ID
- Delete an order
- Add a product to an order
- Remove a product from an order
- Get all orders for a user
- Get all products in an order

### Bonus Features
- Pagination for:
    - Users
    - Products
    - Orders
    - Orders by User
    - Products in an Order
- JWT Authentication (/login)

---

## Tech Stack
- Python 3
- Flask
- Flask-SQL-Alchemy
- Flask-Marshmallow
- Marshmallow
- MySQL
- MySQL Workbench
- Postman
- Flask-JWT-Extended

---

## Database Relationships

### One-to-Many
- One User can have many Orders

### Many-to-Many
- One Order can contain many Products
- One Product can belong to many Orders

This relationship is handles through the order_product association table.

---

## Project Setup
### 1. Clone the repository
### 2. Create Virtual Environment (python3 -m venv venv)

Activate it:

#### Mac:

source venv/bin/activate

#### Windows:

venv\Scripts\activate

### 3. Install Dependencies (pip install)
- Flask
- Flask-SQLAlchemy
- Flask-Marshmallow
- marshmallow-sqlalchemy
- mysql-connector-python
- Flask-JWT-Extended
- python-dotenv

### 4. Configure MySQL Database

Open MySQL Workbench and run:

CREATE DATABASE ecommerce_api;
USE ecommerce_api;

Note: make sure your user is "root" OR change the Database URL in app.py to your user

### 5. Create Environment Variables

Create a .env file in the project root:

touch .env

Add:

DB_PASSWORD=your_mysql_password_here

Replace "your_my_sql_password_here with your local MySQL root password.

### 6. Run the Application

python3 app.py

The server will run locally on:

http://127.0.0.1:5001

**NOTE: Port manually changed in app.py since Apple uses Port 5000 for AirPlay. Make sure you use Port 5001 for testing.

---

## API Endpoints

### Users
- GET /users
- GET /users/<id>
- POST /users
- PUT /users/<id>
- DELETE /users/<id>

### Products
- GET /products
- GET /products/<id>
- POST /products
- PUT /products/<id>
- DELETE /products/<id>

### Orders
- GET /orders
- GET /orders/<id>
- POST /orders
- DELETE /orders/<id>
- PUT /orders/<order_id>/add_product/<product_id>
- DELETE /orders/<order_id>/remove_product/<product_id>
- GET /orders/user/<user_id>
- GET /orders/<order_id>/products

### Authentication
- POST /login

---

## Pagination

Pagination is supported using query parameters:

Example:

GET /products?page=1&per_page=5

Supported on:
- /users
- /products
- /orders
- /orders/user/<user_id>
- /orders/<order_id>/products

---

## Testing

This project was tested using:
- Postman for API endpoint testing
- MySQL Workbench for database verification

A Postman Collection export is included in this project folder for reference and testing

---

## Future Improvements

Potential future improvements:
- User password hashing with bcrypt
- Role-based authentication
- Inventory tracking
- Order totals/checkout calculations
- Payment integration
- Product categories and filtering

