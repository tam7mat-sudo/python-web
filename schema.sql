-- ============================================
-- Cơ sở dữ liệu: shop_db
-- Tạo theo sơ đồ ER trong ảnh của bạn
-- Chạy bằng phpMyAdmin / DBeaver / MySQL CLI
-- Không cần MySQL Workbench
-- ============================================

CREATE DATABASE IF NOT EXISTS shop_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE shop_db;

-- --------------------------------------------
-- Bảng users
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS users (
  id INT(11) NOT NULL AUTO_INCREMENT,
  email VARCHAR(50) NOT NULL,
  password VARCHAR(45) NOT NULL,
  role VARCHAR(45) NOT NULL DEFAULT 'customer',
  PRIMARY KEY (id),
  UNIQUE KEY uk_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------
-- Bảng categories
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
  id INT(11) NOT NULL AUTO_INCREMENT,
  name VARCHAR(128) NOT NULL,
  thumbnail VARCHAR(1024) DEFAULT NULL,
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------
-- Bảng products
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS products (
  id INT(11) NOT NULL AUTO_INCREMENT,
  name VARCHAR(128) NOT NULL,
  description TEXT DEFAULT NULL,
  price DECIMAL(10,0) NOT NULL DEFAULT 0,
  quantity INT(11) NOT NULL DEFAULT 0,
  view INT(11) NOT NULL DEFAULT 0,
  category_id INT(11) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_products_category_id (category_id),
  CONSTRAINT fk_products_category
    FOREIGN KEY (category_id) REFERENCES categories (id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------
-- Bảng orders
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
  id INT(11) NOT NULL AUTO_INCREMENT,
  code VARCHAR(1028) DEFAULT NULL,
  status VARCHAR(1028) NOT NULL DEFAULT 'pending',
  user_id INT(11) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_orders_user_id (user_id),
  CONSTRAINT fk_orders_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------
-- Bảng order_items
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS order_items (
  id INT(11) NOT NULL AUTO_INCREMENT,
  quantity INT(11) NOT NULL,
  price DECIMAL(10,0) NOT NULL,
  order_id INT(11) NOT NULL,
  product_id INT(11) NOT NULL,
  PRIMARY KEY (id),
  KEY idx_order_items_order_id (order_id),
  KEY idx_order_items_product_id (product_id),
  CONSTRAINT fk_order_items_order
    FOREIGN KEY (order_id) REFERENCES orders (id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_order_items_product
    FOREIGN KEY (product_id) REFERENCES products (id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- Dữ liệu mẫu (bỏ dấu -- ở đầu dòng để chạy)
-- ============================================
-- INSERT INTO users (email, password, role) VALUES
-- ('admin@shop.com', '123456', 'admin'),
-- ('user@shop.com', '123456', 'customer');
--
-- INSERT INTO categories (name, thumbnail) VALUES
-- ('Điện thoại', NULL),
-- ('Laptop', NULL);
--
-- INSERT INTO products (name, description, price, quantity, view, category_id) VALUES
-- ('iPhone 15', 'Điện thoại Apple', 20000000, 10, 0, 1),
-- ('Laptop Dell XPS', 'Laptop văn phòng', 25000000, 5, 0, 2);
--
-- INSERT INTO orders (code, status, user_id) VALUES
-- ('ORD001', 'pending', 2);
--
-- INSERT INTO order_items (quantity, price, order_id, product_id) VALUES
-- (1, 20000000, 1, 1);
