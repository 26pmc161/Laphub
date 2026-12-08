-- ==============================================================================
-- LapHub Database Schema Modifications & Migration Script
-- Architecture Evolution: Normalizing Brands, Categories, Products & Cart References
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. Create BRANDS Table
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- ------------------------------------------------------------------------------
-- 2. Create CATEGORIES Table
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- ------------------------------------------------------------------------------
-- 3. Create CART Table (Referenced by orders.cart_id)
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS cart (
    cart_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE SET NULL
);

-- ------------------------------------------------------------------------------
-- 4. Products Table (catalog_laptop / products) Normalization & Migration
--    - Migrate legacy VARCHAR `brand` & `category` strings to `brands` & `categories`
--    - Replace with brand_id and category_id foreign keys
-- ------------------------------------------------------------------------------

-- Step 4A: Data Migration (Populate brands & categories from existing products if not present)
-- Example for systems transitioning from flat products table:
/*
INSERT OR IGNORE INTO brands (name, description)
SELECT DISTINCT brand, brand || ' Official Hardware Manufacturer'
FROM products
WHERE brand IS NOT NULL AND brand != '';

INSERT OR IGNORE INTO categories (name, description)
SELECT DISTINCT category, category || ' Curated Architecture Cluster'
FROM products
WHERE category IS NOT NULL AND category != '';
*/

-- Step 4B: Recreate / Alter Products Table with Foreign Keys
-- (In SQLite, schema modifications removing columns are executed via table recreation)
/*
CREATE TABLE products_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(255) NOT NULL,
    slug VARCHAR(280) UNIQUE,
    sku VARCHAR(100) NOT NULL UNIQUE,
    price DECIMAL(10, 2) NOT NULL,
    original_price DECIMAL(10, 2),
    discount_percent INTEGER DEFAULT 0,
    stock INTEGER DEFAULT 10,
    is_featured BOOLEAN DEFAULT 0,
    is_hot_deal BOOLEAN DEFAULT 0,
    processor VARCHAR(200),
    gpu VARCHAR(200),
    ram VARCHAR(100),
    storage VARCHAR(100),
    display VARCHAR(255),
    operating_system VARCHAR(100),
    chassis_dimensions VARCHAR(255),
    battery_thermals VARCHAR(255),
    io_ports TEXT,
    main_image VARCHAR(1000),
    image_thumb1 VARCHAR(1000),
    image_thumb2 VARCHAR(1000),
    image_thumb3 VARCHAR(1000),
    image_thumb4 VARCHAR(1000),
    rating DECIMAL(3, 2) DEFAULT 4.90,
    review_count INTEGER DEFAULT 120,
    geekbench_score VARCHAR(50),
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    -- New Foreign Key Relationships
    brand_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    FOREIGN KEY (brand_id) REFERENCES brands(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

-- Map existing data with JOIN to brands and categories
INSERT INTO products_new (
    id, title, slug, sku, price, original_price, discount_percent, stock,
    is_featured, is_hot_deal, processor, gpu, ram, storage, display,
    operating_system, chassis_dimensions, battery_thermals, io_ports,
    main_image, image_thumb1, image_thumb2, image_thumb3, image_thumb4,
    rating, review_count, geekbench_score, description, created_at,
    brand_id, category_id
)
SELECT 
    p.id, p.title, p.slug, p.sku, p.price, p.original_price, p.discount_percent, p.stock,
    p.is_featured, p.is_hot_deal, p.processor, p.gpu, p.ram, p.storage, p.display,
    p.operating_system, p.chassis_dimensions, p.battery_thermals, p.io_ports,
    p.main_image, p.image_thumb1, p.image_thumb2, p.image_thumb3, p.image_thumb4,
    p.rating, p.review_count, p.geekbench_score, p.description, p.created_at,
    b.id AS brand_id,
    c.id AS category_id
FROM products p
JOIN brands b ON p.brand = b.name
JOIN categories c ON p.category = c.name;

DROP TABLE products;
ALTER TABLE products_new RENAME TO products;
*/

-- ------------------------------------------------------------------------------
-- 5. Modify ORDERS Table: Add cart_id foreign key referencing cart(cart_id)
-- ------------------------------------------------------------------------------

-- In standard SQL:
-- ALTER TABLE orders ADD COLUMN cart_id INT REFERENCES cart(cart_id);

-- In SQLite (used by LapHub):
-- ALTER TABLE orders_order ADD COLUMN cart_id INTEGER REFERENCES cart(cart_id);
