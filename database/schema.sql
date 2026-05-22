-- VeggieShop MySQL schema
-- Run this once to create the database. Tables themselves are created
-- automatically by SQLAlchemy when the app starts, but this gives you
-- a clean baseline if you prefer to manage schema by hand.

CREATE DATABASE IF NOT EXISTS veggieshop
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE veggieshop;

-- The Flask app will create these tables on first run via db.create_all().
-- This file is provided as documentation of the schema below.

/*
users
  id, name, email (unique), password_hash, phone, is_admin, created_at

categories
  id, name (unique), slug, kind ('vegetable' | 'fruit')

products
  id, name, slug, category_id (FK), price_per_kg, stock_kg,
  image_url, description, rating, is_active, created_at

cart_items
  id, user_id (FK), product_id (FK), quantity_kg, created_at
  UNIQUE(user_id, product_id)

addresses
  id, user_id (FK), full_name, phone, line1, line2, city, state,
  pincode, is_default

orders
  id, user_id (FK), address_id (FK), subtotal, delivery_charge,
  grand_total, payment_method ('cod' | 'online'),
  payment_status ('pending' | 'paid'),
  order_status ('pending' | 'packed' | 'shipped' | 'delivered' | 'cancelled'),
  created_at, updated_at

order_items
  id, order_id (FK), product_id (FK), name_snapshot, price_snapshot,
  quantity_kg, line_total
*/
