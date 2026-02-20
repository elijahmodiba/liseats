-- Create database
-- CREATE DATABASE IF NOT EXISTS fastfood_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- -- Use the database
-- USE fastfood_db;

-- Create initial admin user (password will be set by Django)
INSERT INTO auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
VALUES ('pbkdf2_sha256$600000$...', 1, 'admin', 'Admin', 'User', 'admin@fastfood.com', 1, 1, NOW());

-- Insert categories
INSERT INTO core_category (name, slug, description, display_order) VALUES
('Chips', 'chips', 'Crispy fried potato chips in various sizes and flavors', 1),
('Wings', 'wings', 'Juicy chicken wings with different sauces', 2),
('Kotas', 'kotas', 'South African street food - hollowed out bread filled with curry', 3),
('Burgers', 'burgers', 'Classic and specialty burgers', 4),
('Drinks', 'drinks', 'Soft drinks and beverages', 5),
('Desserts', 'desserts', 'Sweet treats and desserts', 6);

-- Insert products
INSERT INTO core_product (name, category_id, description, ingredients, calories, size, price, is_available, preparation_time) VALUES
('Regular Chips', 1, 'Classic salted potato chips', 'Potatoes, vegetable oil, salt', 300, 'S', 2.00, 1, 10),
('Regular Chips', 1, 'Classic salted potato chips', 'Potatoes, vegetable oil, salt', 450, 'M', 3.00, 1, 10),
('Regular Chips', 1, 'Classic salted potato chips', 'Potatoes, vegetable oil, salt', 600, 'L', 4.00, 1, 10),
('Cheesy Chips', 1, 'Chips topped with melted cheese', 'Potatoes, vegetable oil, cheese sauce', 450, 'S', 3.00, 1, 12),
('Cheesy Chips', 1, 'Chips topped with melted cheese', 'Potatoes, vegetable oil, cheese sauce', 600, 'M', 4.00, 1, 12),
('Cheesy Chips', 1, 'Chips topped with melted cheese', 'Potatoes, vegetable oil, cheese sauce', 800, 'L', 5.00, 1, 12),
('Buffalo Wings', 2, 'Spicy buffalo sauce coated wings', 'Chicken wings, buffalo sauce, butter', 350, '5P', 5.00, 1, 15),
('Buffalo Wings', 2, 'Spicy buffalo sauce coated wings', 'Chicken wings, buffalo sauce, butter', 700, '10P', 8.00, 1, 15),
('Buffalo Wings', 2, 'Spicy buffalo sauce coated wings', 'Chicken wings, buffalo sauce, butter', 1400, '20P', 12.00, 1, 15),
('BBQ Wings', 2, 'Sweet and tangy BBQ wings', 'Chicken wings, BBQ sauce', 350, '5P', 5.00, 1, 15),
('BBQ Wings', 2, 'Sweet and tangy BBQ wings', 'Chicken wings, BBQ sauce', 700, '10P', 8.00, 1, 15),
('BBQ Wings', 2, 'Sweet and tangy BBQ wings', 'Chicken wings, BBQ sauce', 1400, '20P', 12.00, 1, 15),
('Classic Kota', 3, 'Bread filled with chips, cheese and polony', 'Bread, chips, cheese, polony, atchar', 800, 'M', 6.00, 1, 20),
('Deluxe Kota', 3, 'Bread filled with chips, cheese, russian and egg', 'Bread, chips, cheese, russian, egg, atchar', 1000, 'L', 8.00, 1, 20),
('Chicken Burger', 4, 'Crispy chicken fillet burger', 'Burger bun, chicken fillet, lettuce, tomato, mayo', 550, 'M', 7.00, 1, 15),
('Beef Burger', 4, 'Juicy beef patty burger', 'Burger bun, beef patty, cheese, lettuce, tomato, onion', 650, 'M', 8.00, 1, 15),
('Coca-Cola', 5, 'Classic Coca-Cola soft drink', 'Carbonated water, sugar, caramel color, phosphoric acid', 140, 'S', 1.50, 1, 2),
('Coca-Cola', 5, 'Classic Coca-Cola soft drink', 'Carbonated water, sugar, caramel color, phosphoric acid', 200, 'M', 2.00, 1, 2),
('Coca-Cola', 5, 'Classic Coca-Cola soft drink', 'Carbonated water, sugar, caramel color, phosphoric acid', 300, 'L', 2.50, 1, 2),
('Ice Cream', 6, 'Vanilla ice cream cone', 'Milk, cream, sugar, vanilla extract', 200, 'S', 2.00, 1, 5),
('Ice Cream', 6, 'Vanilla ice cream cone', 'Milk, cream, sugar, vanilla extract', 300, 'M', 3.00, 1, 5),
('Ice Cream', 6, 'Vanilla ice cream cone', 'Milk, cream, sugar, vanilla extract', 400, 'L', 4.00, 1, 5);