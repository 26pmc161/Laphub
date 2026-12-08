from django.test import TestCase, Client
from django.urls import reverse
from apps.catalog.models import Brand, Category, Laptop
from apps.orders.models import Order, OrderItem
from apps.accounts.models import UserProfile
from django.contrib.auth.models import User
from decimal import Decimal
import json

class LapHubCoreTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.brand = Brand.objects.create(name='ASUS ROG', slug='asus-rog')
        self.category = Category.objects.create(name='Extreme Gaming', slug='extreme-gaming')
        self.laptop = Laptop.objects.create(
            title='ASUS ROG Zephyrus G16 (2024)',
            slug='asus-rog-zephyrus-g16-2024',
            sku='ASUS-ROG-G16-2024',
            brand=self.brand,
            category=self.category,
            price=Decimal('2499.00'),
            stock=20,
            processor='Intel Core Ultra 9',
            gpu='RTX 4080 12GB',
            ram='32GB',
            storage='2TB NVMe',
            display='16-inch 2.5K OLED 240Hz',
            main_image='https://example.com/laptop.png'
        )

        self.user = User.objects.create_user(username='testbuyer', email='testbuyer@example.com', password='password123')

    def test_homepage_loads(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ROG Strix SCAR 18')
        self.assertContains(response, 'LapHub')

    def test_catalog_list_and_search(self):
        response = self.client.get(reverse('catalog:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Zephyrus G16')

        # Test search query
        search_res = self.client.get(reverse('catalog:list'), {'q': 'Zephyrus'})
        self.assertEqual(search_res.status_code, 200)
        self.assertContains(search_res, 'Zephyrus G16')

    def test_category_and_deals_nav_highlighting(self):
        # 1. When on all laptops (default catalog), Laptops is highlighted, Deals is not
        res_laptops = self.client.get(reverse('catalog:list'))
        content_laptops = res_laptops.content.decode('utf-8')
        # Check that Laptops has the active border/styling
        self.assertIn('>Laptops</a>', content_laptops)
        self.assertTrue('border-b-2 border-primary-container pb-1 font-semibold font-label-lg text-label-lg" href="/catalog/">Laptops</a>' in content_laptops)
        # Check that Deals does not have active styling
        self.assertFalse('border-b-2 border-primary-container pb-1 font-semibold font-label-lg text-label-lg flex items-center gap-1" href="/catalog/?sort=price-asc">\n          Deals' in content_laptops)

        # 2. When on Deals (?sort=price-asc), Deals is highlighted, Laptops is not
        res_deals = self.client.get(reverse('catalog:list'), {'sort': 'price-asc'})
        content_deals = res_deals.content.decode('utf-8')
        self.assertTrue('border-b-2 border-primary-container pb-1 font-semibold font-label-lg text-label-lg flex items-center gap-1" href="/catalog/?sort=price-asc">\n          Deals' in content_deals)
        self.assertFalse('border-b-2 border-primary-container pb-1 font-semibold font-label-lg text-label-lg" href="/catalog/">Laptops</a>' in content_deals)

        # 3. When on Deals (?deals=1), Deals is also highlighted, Laptops is not
        res_deals_flag = self.client.get(reverse('catalog:list'), {'deals': '1'})
        content_deals_flag = res_deals_flag.content.decode('utf-8')
        self.assertTrue('border-b-2 border-primary-container pb-1 font-semibold font-label-lg text-label-lg flex items-center gap-1" href="/catalog/?sort=price-asc">\n          Deals' in content_deals_flag)
        self.assertFalse('border-b-2 border-primary-container pb-1 font-semibold font-label-lg text-label-lg" href="/catalog/">Laptops</a>' in content_deals_flag)

    def test_laptop_detail_page(self):
        response = self.client.get(reverse('catalog:detail', kwargs={'slug': self.laptop.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ASUS ROG Zephyrus G16 (2024)')
        self.assertContains(response, 'RTX 4080 12GB')
        self.assertContains(response, 'Full Technical Specifications')

    def test_cart_add_and_update(self):
        # Anonymous user blocked from adding to cart
        anon_add = self.client.post(reverse('cart:add', kwargs={'laptop_id': self.laptop.id}), {
            'quantity': 1,
            'specs': 'Base Config'
        })
        self.assertEqual(anon_add.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_add.url)

        # Anonymous user blocked from viewing cart
        anon_cart = self.client.get(reverse('cart:detail'))
        self.assertEqual(anon_cart.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_cart.url)

        # Authenticated user can add and view cart
        self.client.force_login(self.user)
        add_res = self.client.post(reverse('cart:add', kwargs={'laptop_id': self.laptop.id}), {
            'quantity': 1,
            'specs': 'Base Config'
        })
        self.assertEqual(add_res.status_code, 302)

        # View cart
        cart_page = self.client.get(reverse('cart:detail'))
        self.assertEqual(cart_page.status_code, 200)
        self.assertContains(cart_page, 'Cart Hardware Manifest')
        self.assertContains(cart_page, '2499.00')

    def test_checkout_and_order_creation(self):
        # Anonymous checkout blocked
        anon_checkout = self.client.get(reverse('orders:checkout'))
        self.assertEqual(anon_checkout.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_checkout.url)

        # Authenticated user checkout
        self.client.force_login(self.user)
        self.client.post(reverse('cart:add', kwargs={'laptop_id': self.laptop.id}), {'quantity': 1})
        
        # Post checkout form
        checkout_res = self.client.post(reverse('orders:checkout'), {
            'fullName': 'Elena Rostova',
            'corporateEmail': 'elena@quantum.io',
            'phoneNumber': '+1 (415) 890-2391',
            'shippingCountry': 'United States',
            'shippingAddress': '742 Silicon Valley Pkwy',
            'shippingSuite': 'Floor 9',
            'shippingCity': 'San Francisco',
            'shippingState': 'CA',
            'shippingZip': '94107',
            'delivery_method': 'Standard Insured Freight',
            'payment_method': 'Credit / Debit',
        })
        self.assertEqual(checkout_res.status_code, 302)
        
        order = Order.objects.filter(email='elena@quantum.io').first()
        self.assertIsNotNone(order)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.status, 'Order Placed')

    def test_wishlist_requires_authentication(self):
        # Anonymous user cannot toggle or view wishlist
        anon_toggle = self.client.post(reverse('catalog:toggle_wishlist', kwargs={'laptop_id': self.laptop.id}))
        self.assertEqual(anon_toggle.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_toggle.url)

        anon_view = self.client.get(reverse('catalog:wishlist'))
        self.assertEqual(anon_view.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_view.url)

        # Authenticated user can toggle and view wishlist
        self.client.force_login(self.user)
        auth_toggle = self.client.post(reverse('catalog:toggle_wishlist', kwargs={'laptop_id': self.laptop.id}), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(auth_toggle.status_code, 200)
        self.assertEqual(auth_toggle.json()['status'], 'success')
        self.assertEqual(auth_toggle.json()['action'], 'added')

        auth_view = self.client.get(reverse('catalog:wishlist'))
        self.assertEqual(auth_view.status_code, 200)
        self.assertContains(auth_view, self.laptop.title)

    def test_order_cancellation_srs_requirement(self):
        order = Order.objects.create(
            order_number='#LH-TEST-001',
            full_name='Alex Mercer',
            email='alex@test.com',
            phone='1234567890',
            street_address='123 Tech St',
            city='Seattle',
            state='WA',
            zip_code='98101',
            total_amount=Decimal('2499.00'),
            status='Order Placed'
        )
        cancel_res = self.client.post(reverse('accounts:cancel_order', kwargs={'order_id': order.id}))
        self.assertEqual(cancel_res.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, 'Cancelled')

    def test_admin_portal_dashboard_and_add_hardware(self):
        response = self.client.get(reverse('admin_portal:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Executive Management')
        self.assertContains(response, 'Hardware Inventory Management')

        # Add hardware SKU via modal post
        add_sku_res = self.client.post(reverse('admin_portal:add_laptop'), {
            'title': 'Razer Blade 18 Ultra',
            'sku': 'RZR-BLD18-2025',
            'brand': 'Razer',
            'category': 'Extreme Gaming',
            'stock': 15,
            'specs': 'Intel Core i9 / RTX 4090',
            'price': '4299.00'
        })
        self.assertEqual(add_sku_res.status_code, 302)
        new_lap = Laptop.objects.filter(sku='RZR-BLD18-2025').first()
        self.assertIsNotNone(new_lap)
        self.assertEqual(new_lap.stock, 15)

    def test_admin_portal_add_laptop_slug_collision_resolution(self):
        # Create 'Workstations' with slug 'workstation'
        workstations_cat = Category.objects.create(name='Workstations', slug='workstation')
        
        # User submits 'Workstation' (singular)
        add_res = self.client.post(reverse('admin_portal:add_laptop'), {
            'title': 'DELL 15',
            'sku': 'ODC1525002001RINB1',
            'brand': 'Dell Technologies',
            'category': 'Workstation',
            'stock': 5,
            'specs': 'Intel core 3 100U',
            'price': '60000.00'
        })
        self.assertEqual(add_res.status_code, 302)
        dell_laptop = Laptop.objects.filter(sku='ODC1525002001RINB1').first()
        self.assertIsNotNone(dell_laptop)
        # Should link to workstations_cat
        self.assertEqual(dell_laptop.category, workstations_cat)

        # Duplicate SKU test
        dup_res = self.client.post(reverse('admin_portal:add_laptop'), {
            'title': 'DELL 15 Duplicate',
            'sku': 'ODC1525002001RINB1',
            'brand': 'Dell Technologies',
            'category': 'Workstations',
            'stock': 1,
            'specs': 'Intel core 3 100U',
            'price': '60000.00'
        })
        self.assertEqual(dup_res.status_code, 302)

    def test_schema_modifications_brand_category_cart_and_order_association(self):
        # 1. Test Brand description
        brand = Brand.objects.create(name='MSI Gaming', slug='msi-gaming', description='High performance gaming laptops.')
        self.assertEqual(brand.description, 'High performance gaming laptops.')
        
        # 2. Test Product alias
        from apps.catalog.models import Product
        self.assertIs(Product, Laptop)

        # 3. Test Cart model and Order cart_id FK
        from apps.cart.models import Cart
        cart = Cart.objects.create(session_key='test_session_cart')
        order = Order.objects.create(
            order_number='#LH-TEST-CART-01',
            cart=cart,
            full_name='Tester Person',
            email='tester@test.com',
            phone='1234567890',
            street_address='123 Road',
            city='Seattle',
            state='WA',
            zip_code='98101',
            total_amount=Decimal('1500.00'),
            status='Order Placed'
        )
        self.assertEqual(order.cart_id, cart.cart_id)
        self.assertEqual(order.cart, cart)

    def test_admin_portal_add_laptop_with_brand_id_and_category_id(self):
        brand = Brand.objects.create(name='Gigabyte Aorus', slug='gigabyte-aorus', description='Esports rigs.')
        category = Category.objects.create(name='Thin & Light', slug='thin-light', description='Ultraportables.')

        res = self.client.post(reverse('admin_portal:add_laptop'), {
            'title': 'Aorus 17X Flagship',
            'sku': 'GB-AOR-17X-2025',
            'brand_id': brand.id,
            'category_id': category.id,
            'stock': 12,
            'specs': 'Intel Core i9 14900HX / RTX 4090',
            'price': '3799.00'
        })
        self.assertEqual(res.status_code, 302)
        new_lap = Laptop.objects.filter(sku='GB-AOR-17X-2025').first()
        self.assertIsNotNone(new_lap)
        self.assertEqual(new_lap.brand_id, brand.id)
        self.assertEqual(new_lap.category_id, category.id)
        self.assertEqual(new_lap.brand, brand)
        self.assertEqual(new_lap.category, category)

    def test_catalog_api_endpoints(self):
        # 1. API Brands
        res_brands = self.client.get(reverse('catalog:api_brands'))
        self.assertEqual(res_brands.status_code, 200)
        data_brands = res_brands.json()
        self.assertEqual(data_brands['status'], 'success')
        self.assertTrue(len(data_brands['brands']) >= 1)
        self.assertIn('description', data_brands['brands'][0])

        # 2. API Categories
        res_cats = self.client.get(reverse('catalog:api_categories'))
        self.assertEqual(res_cats.status_code, 200)
        data_cats = res_cats.json()
        self.assertEqual(data_cats['status'], 'success')
        self.assertTrue(len(data_cats['categories']) >= 1)

        # 3. API Products GET
        res_prods = self.client.get(reverse('catalog:api_products'))
        self.assertEqual(res_prods.status_code, 200)
        data_prods = res_prods.json()
        self.assertEqual(data_prods['status'], 'success')
        self.assertEqual(data_prods['products'][0]['brand_id'], self.brand.id)
        self.assertEqual(data_prods['products'][0]['category_id'], self.category.id)

        # 4. API Products POST (Create with brand_id and category_id)
        res_create = self.client.post(
            reverse('catalog:api_products'),
            data=json.dumps({
                'title': 'Framework Laptop 16',
                'sku': 'FRM-16-7840HS',
                'brand_id': self.brand.id,
                'category_id': self.category.id,
                'price': '1999.00',
                'stock': 15,
                'processor': 'Ryzen 7 7840HS',
                'gpu': 'Radeon RX 7700S'
            }),
            content_type='application/json'
        )
        self.assertEqual(res_create.status_code, 201)
        created_data = res_create.json()
        self.assertEqual(created_data['product']['sku'], 'FRM-16-7840HS')
        self.assertEqual(created_data['product']['brand_id'], self.brand.id)

    def test_orders_api_endpoint(self):
        from apps.cart.models import Cart
        cart = Cart.objects.create(session_key='test_api_cart')
        Order.objects.create(
            order_number='#LH-TEST-API-01',
            cart=cart,
            full_name='API Order Client',
            email='api@client.io',
            phone='1234567890',
            street_address='456 Cloud Way',
            city='San Jose',
            state='CA',
            zip_code='95112',
            total_amount=Decimal('2800.00'),
            status='Order Placed'
        )

        res = self.client.get(reverse('orders:api_orders'))
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['status'], 'success')
        self.assertTrue(len(data['orders']) >= 1)
        api_order = next(o for o in data['orders'] if o['order_number'] == '#LH-TEST-API-01')
        self.assertEqual(api_order['cart_id'], cart.cart_id)

    def test_admin_soft_delete_preserves_record_and_blocks_customer_access(self):
        # Place an order referencing self.laptop before deletion
        self.client.force_login(self.user)
        self.client.post(reverse('cart:add', kwargs={'laptop_id': self.laptop.id}), {'quantity': 1})
        self.client.post(reverse('orders:checkout'), {
            'fullName': 'Test Buyer',
            'corporateEmail': 'testbuyer@example.com',
            'phoneNumber': '1234567890',
            'shippingCountry': 'United States',
            'shippingAddress': '100 Main St',
            'shippingCity': 'Seattle',
            'shippingState': 'WA',
            'shippingZip': '98101',
        })
        order = Order.objects.get(email='testbuyer@example.com')
        order_item = order.items.first()
        self.assertEqual(order_item.laptop_id, self.laptop.id)

        # Admin soft deletes the product
        del_res = self.client.post(
            reverse('admin_portal:delete_laptop', kwargs={'laptop_id': self.laptop.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(del_res.status_code, 200)
        self.assertEqual(del_res.json()['status'], 'success')

        # Old product remains in DB as Inactive (no new product created)
        self.assertEqual(Laptop.objects.count(), 1)
        self.laptop.refresh_from_db()
        self.assertFalse(self.laptop.is_active)
        self.assertEqual(self.laptop.status, 'Inactive')
        self.assertEqual(self.laptop.title, 'ASUS ROG Zephyrus G16 (2024)')
        self.assertEqual(self.laptop.sku, 'ASUS-ROG-G16-2024')

        # Order history remains intact
        order_item.refresh_from_db()
        self.assertEqual(order_item.laptop.id, self.laptop.id)
        self.assertEqual(order_item.laptop.title, 'ASUS ROG Zephyrus G16 (2024)')

        # Customer-facing catalog & API do not display deleted product
        list_res = self.client.get(reverse('catalog:list'))
        self.assertNotContains(list_res, 'ASUS ROG Zephyrus G16 (2024)')
        api_res = self.client.get(reverse('catalog:api_products'))
        self.assertEqual(len(api_res.json()['products']), 0)

        # Direct product URL returns 404
        detail_res = self.client.get(reverse('catalog:detail', kwargs={'slug': self.laptop.slug}))
        self.assertEqual(detail_res.status_code, 404)

        # Cannot add deleted product to cart or wishlist
        cart_res = self.client.post(
            reverse('cart:add', kwargs={'laptop_id': self.laptop.id}),
            {'quantity': 1},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(cart_res.status_code, 400)

        wish_res = self.client.post(
            reverse('catalog:toggle_wishlist', kwargs={'laptop_id': self.laptop.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(wish_res.status_code, 400)

    def test_admin_edit_replaces_product_and_preserves_old_orders(self):
        # Create an existing order referencing the original product
        self.client.force_login(self.user)
        order = Order.objects.create(
            order_number='#LH-HIST-001',
            user=self.user,
            full_name='Historical Buyer',
            email='hist@example.com',
            phone='1234567890',
            street_address='100 Main St',
            city='Seattle',
            state='WA',
            zip_code='98101',
            subtotal=Decimal('2499.00'),
            tax=Decimal('174.93'),
            total_amount=Decimal('2673.93'),
            status='Delivered',
        )
        order_item = OrderItem.objects.create(
            order=order,
            laptop=self.laptop,
            price=Decimal('2499.00'),
            quantity=1,
            selected_specs='Original Specs'
        )
        old_id = self.laptop.id
        old_slug = self.laptop.slug

        # Admin edits the product (keeping the same SKU, updating title/price/stock)
        edit_res = self.client.post(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': old_id}), {
            'title': 'ASUS ROG Zephyrus G16 (2025 Refresh)',
            'sku': 'ASUS-ROG-G16-2024',
            'brand_id': self.brand.id,
            'category_id': self.category.id,
            'price': '2799.00',
            'stock': '12',
            'processor': 'Intel Core Ultra 9 285H',
            'gpu': 'RTX 5080 16GB',
            'ram': '32GB',
            'storage': '2TB NVMe',
            'display': '16-inch 2.5K OLED 240Hz',
            'description': 'Updated 2025 hardware revision',
        })
        self.assertEqual(edit_res.status_code, 302)

        # Verify two distinct records exist: old (Inactive) and new (In Stock)
        self.assertEqual(Laptop.objects.count(), 2)
        old_product = Laptop.objects.get(id=old_id)
        new_product = Laptop.objects.filter(is_active=True).first()

        self.assertIsNotNone(new_product)
        self.assertNotEqual(new_product.id, old_product.id)
        self.assertFalse(old_product.is_active)
        self.assertEqual(old_product.status, 'Inactive')
        self.assertEqual(old_product.title, 'ASUS ROG Zephyrus G16 (2024)')
        self.assertEqual(old_product.price, Decimal('2499.00'))
        self.assertEqual(old_product.replaced_by, new_product)
        self.assertIn(old_product, new_product.replaced_products.all())

        self.assertTrue(new_product.is_active)
        self.assertEqual(new_product.status, 'In Stock')
        self.assertEqual(new_product.title, 'ASUS ROG Zephyrus G16 (2025 Refresh)')
        self.assertEqual(new_product.price, Decimal('2799.00'))
        self.assertEqual(new_product.stock, 12)

        # Customer catalog displays ONLY the new product
        list_res = self.client.get(reverse('catalog:list'))
        self.assertContains(list_res, 'ASUS ROG Zephyrus G16 (2025 Refresh)')
        self.assertNotContains(list_res, 'ASUS ROG Zephyrus G16 (2024)')

        # Old URL is inaccessible (404), new URL works (200)
        self.assertEqual(self.client.get(reverse('catalog:detail', kwargs={'slug': old_slug})).status_code, 404)
        self.assertEqual(self.client.get(reverse('catalog:detail', kwargs={'slug': new_product.slug})).status_code, 200)

        # Existing order still references old product unchanged
        order_item.refresh_from_db()
        self.assertEqual(order_item.laptop_id, old_id)
        self.assertEqual(order_item.laptop.title, 'ASUS ROG Zephyrus G16 (2024)')
        self.assertEqual(order_item.price, Decimal('2499.00'))

        # Re-editing the already-inactive old product does not create a duplicate active product
        dup_edit_res = self.client.post(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': old_id}), {
            'title': 'Duplicate Attempt',
            'sku': 'ASUS-ROG-G16-DUP',
            'price': '2000.00',
            'stock': '5',
        })
        self.assertEqual(dup_edit_res.status_code, 302)
        self.assertEqual(Laptop.objects.filter(is_active=True).count(), 1)

    def test_edit_transaction_rollback_keeps_old_product_active_on_failure(self):
        from unittest.mock import patch

        old_id = self.laptop.id
        # 1. Validation error (invalid price) must not deactivate old product
        bad_res = self.client.post(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': old_id}), {
            'title': 'Broken Price Edit',
            'sku': self.laptop.sku,
            'price': 'not-a-number',
            'stock': '10',
        })
        self.assertEqual(bad_res.status_code, 302)
        self.laptop.refresh_from_db()
        self.assertTrue(self.laptop.is_active)
        self.assertEqual(self.laptop.status, 'In Stock')
        self.assertIsNone(self.laptop.replaced_by)
        self.assertEqual(Laptop.objects.count(), 1)

        # 2. Unexpected DB error during creation of replacement product rolls back deactivation
        with patch('apps.admin_portal.views.Laptop.objects.create', side_effect=RuntimeError('Simulated DB failure')):
            fail_res = self.client.post(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': old_id}), {
                'title': 'Simulated Fail Edit',
                'sku': self.laptop.sku,
                'price': '2599.00',
                'stock': '10',
            })
        self.assertEqual(fail_res.status_code, 302)
        self.laptop.refresh_from_db()
        self.assertTrue(self.laptop.is_active)
        self.assertEqual(self.laptop.status, 'In Stock')
        self.assertIsNone(self.laptop.replaced_by)
        self.assertEqual(Laptop.objects.count(), 1)

    def test_cannot_checkout_inactive_or_out_of_stock_product_even_if_already_in_cart(self):
        self.client.force_login(self.user)
        # Add active in-stock laptop to cart
        add_res = self.client.post(reverse('cart:add', kwargs={'laptop_id': self.laptop.id}), {'quantity': 1})
        self.assertEqual(add_res.status_code, 302)

        # Admin soft-deletes the product while it's in the customer's cart
        self.client.post(reverse('admin_portal:delete_laptop', kwargs={'laptop_id': self.laptop.id}))

        # Cart page flags unavailable item
        cart_res = self.client.get(reverse('cart:detail'))
        self.assertEqual(cart_res.status_code, 200)
        self.assertContains(cart_res, 'UNAVAILABLE')

        # Cart quantity update is blocked for inactive item
        upd_res = self.client.post(
            reverse('cart:update', kwargs={'laptop_id': self.laptop.id}),
            {'quantity': 2},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(upd_res.status_code, 400)

        # Checkout GET & POST are blocked and no order is created
        checkout_get = self.client.get(reverse('orders:checkout'))
        self.assertEqual(checkout_get.status_code, 302)
        self.assertIn(reverse('cart:detail'), checkout_get.url)

        checkout_post = self.client.post(reverse('orders:checkout'), {
            'fullName': 'Blocked Buyer',
            'corporateEmail': 'blocked@example.com',
            'phoneNumber': '1234567890',
            'shippingCountry': 'United States',
            'shippingAddress': '100 Main St',
            'shippingCity': 'Seattle',
            'shippingState': 'WA',
            'shippingZip': '98101',
        })
        self.assertEqual(checkout_post.status_code, 302)
        self.assertIn(reverse('cart:detail'), checkout_post.url)
        self.assertEqual(Order.objects.filter(email='blocked@example.com').count(), 0)

        # Also test out-of-stock active product cannot be added or checked out
        oos_laptop = Laptop.objects.create(
            title='Out of Stock Rig',
            sku='OOS-RIG-01',
            brand=self.brand,
            category=self.category,
            price=Decimal('1999.00'),
            stock=0,
            processor='Core i7',
            gpu='RTX 4070',
            ram='16GB',
            storage='1TB',
            display='15.6 FHD',
            main_image='https://example.com/oos.png'
        )
        self.assertEqual(oos_laptop.status, 'Out of Stock')
        oos_add = self.client.post(
            reverse('cart:add', kwargs={'laptop_id': oos_laptop.id}),
            {'quantity': 1},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(oos_add.status_code, 400)
        oos_wish = self.client.post(
            reverse('catalog:toggle_wishlist', kwargs={'laptop_id': oos_laptop.id}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(oos_wish.status_code, 400)

    def test_admin_add_and_edit_product_name_and_validation(self):
        # 1. Dashboard renders accessible add and edit modals with title inputs
        dash_res = self.client.get(reverse('admin_portal:dashboard'))
        self.assertEqual(dash_res.status_code, 200)
        self.assertContains(dash_res, 'id="add_laptop_title"')
        self.assertContains(dash_res, 'id="edit_laptop_title"')
        self.assertContains(dash_res, 'items-start justify-center p-4 hidden overflow-y-auto" id="add-laptop-modal"')
        self.assertContains(dash_res, 'items-start justify-center p-4 hidden overflow-y-auto" id="edit-laptop-modal"')

        # 2. Invalid / empty product names rejected on add
        for bad_name in ['', '   ', 'X', '---', '<script>alert(1)</script>']:
            bad_add = self.client.post(reverse('admin_portal:add_laptop'), {
                'title': bad_name,
                'sku': 'BAD-NAME-SKU',
                'brand_id': self.brand.id,
                'category_id': self.category.id,
                'stock': 5,
                'price': '1500.00',
            })
            self.assertEqual(bad_add.status_code, 302)
            self.assertFalse(Laptop.objects.filter(sku='BAD-NAME-SKU').exists())

        # 3. Valid add with product name
        add_res = self.client.post(reverse('admin_portal:add_laptop'), {
            'title': 'ASUS ProArt P16 Studio',
            'sku': 'PROART-P16-2025',
            'brand_id': self.brand.id,
            'category_id': self.category.id,
            'stock': 7,
            'price': '2199.00',
            'processor': 'Ryzen AI 9 HX 370',
            'gpu': 'RTX 4070 8GB',
            'description': 'Creator OLED studio laptop',
        })
        self.assertEqual(add_res.status_code, 302)
        created = Laptop.objects.get(sku='PROART-P16-2025', is_active=True)
        self.assertEqual(created.title, 'ASUS ProArt P16 Studio')

        # 4. Edit modal GET returns current product name
        get_edit = self.client.get(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': created.id}) + '?format=json')
        self.assertEqual(get_edit.status_code, 200)
        self.assertEqual(get_edit.json()['laptop']['title'], 'ASUS ProArt P16 Studio')
        self.assertEqual(get_edit.json()['laptop']['product_name'], 'ASUS ProArt P16 Studio')

        # 5. Invalid product name on edit is rejected without deactivating original product
        bad_edit = self.client.post(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': created.id}), {
            'title': '!!!',
            'sku': 'PROART-P16-2025',
            'price': '2199.00',
            'stock': 7,
        })
        self.assertEqual(bad_edit.status_code, 302)
        created.refresh_from_db()
        self.assertTrue(created.is_active)
        self.assertEqual(created.title, 'ASUS ProArt P16 Studio')

        # 6. Valid edit of product name updates title across admin, catalog, search, and detail
        edit_res = self.client.post(reverse('admin_portal:edit_laptop', kwargs={'laptop_id': created.id}), {
            'title': 'ASUS ProArt P16 Creator Edition',
            'sku': 'PROART-P16-2025',
            'brand_id': self.brand.id,
            'category_id': self.category.id,
            'price': '2199.00',
            'stock': 7,
            'processor': 'Ryzen AI 9 HX 370',
            'gpu': 'RTX 4070 8GB',
            'description': 'Creator OLED studio laptop',
        })
        self.assertEqual(edit_res.status_code, 302)

        updated = Laptop.objects.get(sku='PROART-P16-2025', is_active=True)
        self.assertNotEqual(updated.id, created.id)
        self.assertEqual(updated.title, 'ASUS ProArt P16 Creator Edition')
        self.assertEqual(updated.price, Decimal('2199.00'))
        self.assertEqual(updated.stock, 7)
        self.assertEqual(updated.description, 'Creator OLED studio laptop')

        # Admin dashboard, catalog list, search, and detail page reflect new name
        self.assertContains(self.client.get(reverse('admin_portal:dashboard')), 'ASUS ProArt P16 Creator Edition')
        self.assertContains(self.client.get(reverse('catalog:list')), 'ASUS ProArt P16 Creator Edition')
        self.assertContains(self.client.get(reverse('catalog:list'), {'q': 'Creator Edition'}), 'ASUS ProArt P16 Creator Edition')
        detail_res = self.client.get(reverse('catalog:detail', kwargs={'slug': updated.slug}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'ASUS ProArt P16 Creator Edition')

    def test_registration_with_dob_field(self):
        from datetime import date

        # 1. Registration page renders dob input
        get_res = self.client.get(reverse('accounts:register'))
        self.assertEqual(get_res.status_code, 200)
        self.assertContains(get_res, 'name="dob"')
        self.assertContains(get_res, 'type="date"')

        # 2. Invalid dob formats/ranges rejected
        for bad_dob in ['', 'not-a-date', date.today().isoformat(), '2099-01-01', '1890-05-10']:
            bad_res = self.client.post(reverse('accounts:register'), {
                'name': 'Jane Doe',
                'email': 'jane.dob@example.com',
                'phone': '1234567890',
                'dob': bad_dob,
                'password': 'password123',
            })
            self.assertEqual(bad_res.status_code, 200)
            self.assertFalse(User.objects.filter(email='jane.dob@example.com').exists())

        # 2b. Invalid name, email, phone, and short password rejected
        for payload in [
            {'name': 'J', 'email': 'jane.dob@example.com', 'phone': '1234567890', 'dob': '1998-05-14', 'password': 'password123'},
            {'name': 'Jane Doe', 'email': 'bad-email', 'phone': '1234567890', 'dob': '1998-05-14', 'password': 'password123'},
            {'name': 'Jane Doe', 'email': 'jane.dob@example.com', 'phone': '123', 'dob': '1998-05-14', 'password': 'password123'},
            {'name': 'Jane Doe', 'email': 'jane.dob@example.com', 'phone': '1234567890', 'dob': '1998-05-14', 'password': '123'},
        ]:
            bad_res = self.client.post(reverse('accounts:register'), payload)
            self.assertEqual(bad_res.status_code, 200)
            self.assertFalse(User.objects.filter(email='jane.dob@example.com').exists())

        # 3. Valid registration saves user and profile, does not auto-login, and redirects to login page
        ok_res = self.client.post(reverse('accounts:register'), {
            'name': 'Jane Doe',
            'email': 'jane.dob@example.com',
            'phone': '1234567890',
            'dob': '1998-05-14',
            'password': 'password123',
        })
        self.assertRedirects(ok_res, reverse('accounts:login'))
        self.assertNotIn('_auth_user_id', self.client.session)
        created_user = User.objects.get(email='jane.dob@example.com')
        self.assertEqual(created_user.first_name, 'Jane')
        self.assertEqual(created_user.last_name, 'Doe')
        self.assertEqual(created_user.profile.phone_number, '1234567890')
        self.assertEqual(created_user.profile.dob, date(1998, 5, 14))

    def test_login_with_dob_and_age_restrictions(self):
        from datetime import date, timedelta

        today = date.today()

        def dob_for_age(years, day_offset=0):
            try:
                base = today.replace(year=today.year - years)
            except ValueError:
                base = today.replace(year=today.year - years, day=28)
            return base + timedelta(days=day_offset)

        # Registration page shows Date of Birth (DOB)
        reg_page = self.client.get(reverse('accounts:register'))
        self.assertEqual(reg_page.status_code, 200)
        self.assertContains(reg_page, 'Date of Birth (DOB)')

        # Login page uses email_or_username + password
        login_page = self.client.get(reverse('accounts:login'))
        self.assertEqual(login_page.status_code, 200)
        self.assertContains(login_page, 'name="email_or_username"')
        self.assertContains(login_page, 'name="password"')

        # Create users: missing DOB, underage (<25), birthday tomorrow (24), eligible (25 & 40), over 40 (41 & 45)
        no_dob_user = User.objects.create_user(username='nodob@example.com', email='nodob@example.com', password='password123')

        young_user = User.objects.create_user(username='young@example.com', email='young@example.com', password='password123')
        young_user.profile.dob = dob_for_age(25, day_offset=1)  # turns 25 tomorrow -> currently 24
        young_user.profile.save()

        old_user = User.objects.create_user(username='old@example.com', email='old@example.com', password='password123')
        old_user.profile.dob = dob_for_age(41)
        old_user.profile.save()

        valid_user_25 = User.objects.create_user(username='valid25@example.com', email='valid25@example.com', password='password123')
        valid_user_25.profile.dob = dob_for_age(25)
        valid_user_25.profile.save()

        valid_user_40 = User.objects.create_user(username='valid40@example.com', email='valid40@example.com', password='password123')
        valid_user_40.profile.dob = dob_for_age(40)
        valid_user_40.profile.save()

        # 1. Missing DOB blocked
        res_missing = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'nodob@example.com',
            'password': 'password123',
        })
        self.assertEqual(res_missing.status_code, 200)
        self.assertContains(res_missing, 'Date of birth is missing or invalid')
        self.assertNotIn('_auth_user_id', self.client.session)

        # 2. Age < 25 (24, birthday tomorrow) blocked with exact message
        res_young = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'young@example.com',
            'password': 'password123',
        })
        self.assertEqual(res_young.status_code, 200)
        self.assertContains(res_young, 'Access Denied! You must be at least 25 years old to log in.')
        self.assertNotIn('_auth_user_id', self.client.session)

        # 3. Age > 40 blocked with exact message
        res_old = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'old@example.com',
            'password': 'password123',
        })
        self.assertEqual(res_old.status_code, 200)
        self.assertContains(res_old, 'Access Denied! Only users aged 25 to 40 are eligible to log in.')
        self.assertNotIn('_auth_user_id', self.client.session)

        # 4. Wrong password for eligible user blocked
        res_bad_pw = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'valid25@example.com',
            'password': 'wrongpassword',
        })
        self.assertEqual(res_bad_pw.status_code, 200)
        self.assertContains(res_bad_pw, 'Invalid authentication credentials')
        self.assertNotIn('_auth_user_id', self.client.session)

        # 5. Eligible age 25 logs in successfully
        res_ok_25 = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'valid25@example.com',
            'password': 'password123',
        })
        self.assertEqual(res_ok_25.status_code, 302)
        self.assertEqual(int(self.client.session['_auth_user_id']), valid_user_25.id)

        # 6. Logout and verify eligible age 40 logs in successfully
        self.client.logout()
        res_ok_40 = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'valid40@example.com',
            'password': 'password123',
        })
        self.assertEqual(res_ok_40.status_code, 302)
        self.assertEqual(int(self.client.session['_auth_user_id']), valid_user_40.id)

        # 7. Admin/staff user without DOB logs in directly to admin portal without DOB error
        self.client.logout()
        admin_user = User.objects.create_user(
            username='admin@laphub.com',
            email='admin@laphub.com',
            password='adminpassword',
            is_staff=True,
            is_superuser=True,
        )
        res_admin = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'admin@laphub.com',
            'password': 'adminpassword',
        })
        self.assertRedirects(res_admin, reverse('admin_portal:dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), admin_user.id)

    def test_cart_persists_across_logout_and_login(self):
        from datetime import date, timedelta

        today = date.today()
        try:
            eligible_dob = today.replace(year=today.year - 30)
        except ValueError:
            eligible_dob = today.replace(year=today.year - 30, day=28)

        buyer = User.objects.create_user(
            username='persistent@example.com',
            email='persistent@example.com',
            password='password123',
        )
        buyer.profile.dob = eligible_dob
        buyer.profile.save()

        # 1. Login and add product to cart
        login_res = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'persistent@example.com',
            'password': 'password123',
        })
        self.assertEqual(login_res.status_code, 302)

        add_res = self.client.post(
            reverse('cart:add', kwargs={'laptop_id': self.laptop.id}),
            {'quantity': 2, 'specs': '32GB RAM'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(add_res.status_code, 200)
        self.assertEqual(add_res.json()['cart_count'], 2)

        # 2. Logout (flushes session)
        logout_res = self.client.get(reverse('accounts:logout'))
        self.assertEqual(logout_res.status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

        # 3. Log in again as the same user
        relogin_res = self.client.post(reverse('accounts:login'), {
            'email_or_username': 'persistent@example.com',
            'password': 'password123',
        })
        self.assertEqual(relogin_res.status_code, 302)

        # 4. Cart still contains the previously added item and quantity
        cart_res = self.client.get(reverse('cart:detail'))
        self.assertEqual(cart_res.status_code, 200)
        self.assertContains(cart_res, self.laptop.title)
        self.assertEqual(cart_res.context['cart_count'], 2)

        # 5. Completing checkout clears the persistent cart
        checkout_res = self.client.post(reverse('orders:checkout'), {
            'fullName': 'Persistent Buyer',
            'corporateEmail': 'persistent@example.com',
            'phoneNumber': '1234567890',
            'shippingCountry': 'United States',
            'shippingAddress': '100 Main St',
            'shippingCity': 'Seattle',
            'shippingState': 'WA',
            'shippingZip': '98101',
        })
        self.assertEqual(checkout_res.status_code, 302)
        after_cart = self.client.get(reverse('cart:detail'))
        self.assertEqual(after_cart.context['cart_count'], 0)

