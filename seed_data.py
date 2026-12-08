import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'laphub_core.settings')
django.setup()

from django.contrib.auth.models import User
from apps.catalog.models import Brand, Category, Laptop, LaptopReview
from apps.accounts.models import UserProfile
from apps.cart.models import Cart
from apps.orders.models import Order, OrderItem
from decimal import Decimal

def seed():
    print("--- Initializing LapHub Database Seeding ---")

    admin_password = os.environ.get('LAPHUB_DEMO_ADMIN_PASSWORD')
    customer_password = os.environ.get('LAPHUB_DEMO_CUSTOMER_PASSWORD')
    if not admin_password or not customer_password:
        raise RuntimeError(
            'Set LAPHUB_DEMO_ADMIN_PASSWORD and LAPHUB_DEMO_CUSTOMER_PASSWORD '
            'before seeding demo users.'
        )

    # 1. Users
    admin_user, _ = User.objects.get_or_create(
        username='admin@laphub.com',
        defaults={
            'email': 'admin@laphub.com',
            'first_name': 'Super',
            'last_name': 'Administrator',
            'is_staff': True,
            'is_superuser': True
        }
    )
    admin_user.set_password(admin_password)
    admin_user.save()

    customer_user, _ = User.objects.get_or_create(
        username='alex.vance@quantum-arch.io',
        defaults={
            'email': 'alex.vance@quantum-arch.io',
            'first_name': 'Alex',
            'last_name': 'Vance',
        }
    )
    customer_user.set_password(customer_password)
    customer_user.save()

    profile, _ = UserProfile.objects.get_or_create(user=customer_user)
    profile.phone_number = '+1 (555) 019-8234'
    profile.street_address = '4820 Pike Street, Suite #14B'
    profile.city = 'Seattle'
    profile.state = 'WA'
    profile.zip_code = '98101'
    profile.save()
    print("[OK] Users & Profiles Created")

    # 2. Brands
    brands_data = [
        ('ASUS ROG', 'asus-rog', 'Strix & Zephyrus', 'sports_esports', 'Republic of Gamers delivers cutting-edge esports hardware and liquid metal cooling solutions.'),
        ('Apple Inc.', 'apple', 'Silicon M-Series', 'laptop_mac', 'Apple Silicon unibody systems engineered for heavy compute, high-efficiency media engines, and extreme battery life.'),
        ('Lenovo', 'lenovo', 'ThinkPad & Legion', 'memory', 'World-renowned ThinkPad military-tested chassis and AI-tuned Legion gaming rigs.'),
        ('Dell Technologies', 'dell', 'XPS & Precision', 'rocket_launch', 'Precision mobile engineering workstations and CNC machined XPS ultrabooks.'),
        ('Razer', 'razer', 'Blade Series', 'terminal', 'Anodized CNC unibody laptops designed for high-refresh esports competition and studio creators.'),
        ('HP', 'hp', 'Omen Transcend', 'bolt', 'Omen gaming and ZBook mobile workstations with vapor chamber cooling systems.'),
    ]
    brand_objs = {}
    for name, slug, tier, icon, desc in brands_data:
        b, _ = Brand.objects.get_or_create(name=name, defaults={'slug': slug, 'tier_label': tier, 'icon_name': icon, 'description': desc})
        if not b.description:
            b.description = desc
            b.save()
        brand_objs[name] = b
    print("[OK] Brands Seeded")

    # 3. Categories
    categories_data = [
        ('Extreme Gaming', 'extreme-gaming', 'HIGH-TGP GPUS', 'Flagship gaming powerhouses with overclocked cooling and high-refresh displays.'),
        ('Workstations', 'workstation', 'ISV CERTIFIED', 'Heavy compute mobile workstations for 3D modeling, simulation, and CAD rendering.'),
        ('Ultrabooks', 'ultrabook', 'SUB-1.2KG ULTRA-PORTABLE', 'Ultra-thin magnesium and carbon chassis with all-day battery life and OLED panels.'),
        ('Enterprise Business', 'enterprise', 'vPRO & TPM 2.0', 'Fleet-ready secure enterprise notebooks with hardware biometric protection.'),
        ('Student Essentials', 'student', 'CAMPUS ACCREDITED', 'Reliable, efficient notebooks with spill-resistant construction.'),
    ]
    cat_objs = {}
    for name, slug, badge, desc in categories_data:
        c, _ = Category.objects.get_or_create(name=name, defaults={'slug': slug, 'badge_text': badge, 'description': desc})
        cat_objs[name] = c
    print("[OK] Categories Seeded")

    # 4. Laptops (from Stitch Project Source Code)
    laptops_data = [
        {
            'title': 'ASUS ROG Zephyrus G16 (2024)',
            'slug': 'asus-rog-zephyrus-g16-2024',
            'sku': 'ASUS-ROG-G16-2024',
            'brand': brand_objs['ASUS ROG'],
            'category': cat_objs['Extreme Gaming'],
            'price': Decimal('207400.00'),
            'original_price': Decimal('232300.00'),
            'discount_percent': 11,
            'stock': 24,
            'is_featured': True,
            'is_hot_deal': True,
            'processor': 'Intel Core Ultra 9 185H',
            'gpu': 'RTX 4080 12GB',
            'ram': '32GB LPDDR5X 7467MHz',
            'storage': '2TB PCIe 4.0 NVMe',
            'display': '16-inch 2.5K OLED 240Hz 0.2ms',
            'operating_system': 'Windows 11 Pro 64-bit',
            'chassis_dimensions': '35.4 x 24.6 x 1.49 cm, 1.85 kg',
            'battery_thermals': '90WHrs Li-ion, 240W GaN Adapter, Liquid Metal',
            'io_ports': 'Thunderbolt 4, USB 3.2 Gen 2 Type-C, HDMI 2.1, SD Express 7.0',
            'main_image': 'https://lh3.googleusercontent.com/aida-public/AB6AXu-peVqvTXHVEIOk4RtzXlKLQqlnr3tWUofAcy0x-F_dey1P9NlJmzDIKLf7YNLuIrF-LLyK_u0TNx_QJ2W8rJ-9qDvv6PBwUQvfUlP1Zmu6H9VDBzEAWhynpczC1xQg0RDESIQOeIve5yO0lkcnBQ741Z6MtOsCnuol9rWaAnnW0drkUx5L3jF4_GZcpuhXzgaEHbebkK71R8GDJedHtuTBjkzvmrNx8gzrGQGK3h_k2idDDY3C3_PdQ',
            'rating': Decimal('4.9'),
            'review_count': 348,
            'description': 'Ultra-slim 16-inch creator & esports flagship. CNC milled unibody, ROG Nebula OLED 0.2ms display, and dedicated neural processing silicon.',
        },
        {
            'title': 'MacBook Pro 16" M3 Max',
            'slug': 'macbook-pro-16-m3-max',
            'sku': 'APL-MBP16-M3X-48',
            'brand': brand_objs['Apple Inc.'],
            'category': cat_objs['Workstations'],
            'price': Decimal('298700.00'),
            'original_price': Decimal('331900.00'),
            'discount_percent': 10,
            'stock': 12,
            'is_featured': True,
            'is_hot_deal': True,
            'processor': 'Apple M3 Max 16-Core',
            'gpu': 'Apple 40-Core GPU',
            'ram': '48GB Unified Memory',
            'storage': '1TB NVMe Gen4',
            'display': '16.2-inch Liquid Retina XDR 120Hz',
            'operating_system': 'macOS Sonoma Pre-loaded',
            'chassis_dimensions': '35.5 x 24.8 x 1.68 cm, 2.16 kg',
            'battery_thermals': '100WHrs Li-ion, 140W USB-C Power Adapter',
            'io_ports': '3x Thunderbolt 4, HDMI, SDXC card slot, MagSafe 3',
            'main_image': 'https://lh3.googleusercontent.com/aida-public/AB6AXuDHQikvL6No7oRsnDgKCkDlmzoparadHflWHihNbJ8f7mj6XtS9WPxid08arCsmfJrYTVJwoj5tJzrqZo6ZmyvG_5bJayHR-Jt1RmWba_DbzC2gT9esn_gofy-7_q49yT9bJ0eEZGN6kdPLXRHZWW5OxgyYK4nBgLM5x-KwXbiAHmRacwQNo6Cngz-LNSR5htCLxBV1bKhi12e3KY8Os_2b5dtGAnTkHO5FiNDjacZjvKDgTna3AF7VLg',
            'rating': Decimal('5.0'),
            'review_count': 214,
            'description': 'The most advanced Mac laptop ever. Engineered for extreme computing workflows with unified memory architecture and industry-leading battery endurance.',
        },
        {
            'title': 'Lenovo ThinkPad P1 Gen 6',
            'slug': 'lenovo-thinkpad-p1-gen-6',
            'sku': 'LNV-TP-P1G6-ADA',
            'brand': brand_objs['Lenovo'],
            'category': cat_objs['Workstations'],
            'price': Decimal('286350.00'),
            'original_price': Decimal('315300.00'),
            'discount_percent': 9,
            'stock': 8,
            'is_featured': False,
            'is_hot_deal': False,
            'processor': 'Intel Core i9-13900H',
            'gpu': 'RTX 4000 Ada Generation 12GB',
            'ram': '64GB DDR5 ECC Memory',
            'storage': '2TB NVMe PCIe 4.0',
            'display': '16-inch 4K OLED Touch 100% DCI-P3',
            'operating_system': 'Windows 11 Pro 64-bit',
            'chassis_dimensions': '35.9 x 25.3 x 1.77 cm, 1.78 kg',
            'battery_thermals': '90WHrs Li-ion, 170W Slim AC Adapter',
            'io_ports': '2x Thunderbolt 4, 2x USB-A 3.2, HDMI 2.1, SD Express 7.0',
            'main_image': 'https://lh3.googleusercontent.com/aida-public/AB6AXuDvCHUaaQamoh0CxTaXuFM230WD3TfZEZ1gDSwQxArrz_F7VOpzNfu_fzJVPNpzcOxopUYrJ8mA6t6iSsy9XEo_ykkhkMAnngGxCE9QsrpOIByxFs6APvHGKx_isry3int4ZL4Cfwpoa2iqtppc4jjXEqHQZKGz7OZ8uinWTXShihpg9KlTOpWpCVJCvEkzThK_C2kSPUYNS_eKEd15c-l1tfLzFmm1R07QyjnKyjIIJ3gj1vopMrW2Gg',
            'rating': Decimal('4.8'),
            'review_count': 84,
            'description': 'Workstation power meets carbon fiber lightness. ISV-certified with professional Ada graphics for certified engineering simulations.',
        },
        {
            'title': 'Dell XPS 16 (9640)',
            'slug': 'dell-xps-16-9640',
            'sku': 'DEL-XPS16-U7-4070',
            'brand': brand_objs['Dell Technologies'],
            'category': cat_objs['Ultrabooks'],
            'price': Decimal('240600.00'),
            'original_price': Decimal('257200.00'),
            'discount_percent': 6,
            'stock': 18,
            'is_featured': False,
            'is_hot_deal': False,
            'processor': 'Intel Core Ultra 7 155H',
            'gpu': 'RTX 4070 8GB GDDR6',
            'ram': '32GB LPDDR5X 7467MHz',
            'storage': '1TB NVMe PCIe 4.0',
            'display': '16.3-inch 4K+ OLED InfinityEdge Touch',
            'operating_system': 'Windows 11 Pro 64-bit',
            'chassis_dimensions': '35.8 x 24.0 x 1.87 cm, 2.13 kg',
            'battery_thermals': '99.5WHrs Li-ion, 130W Type-C GaN Adapter',
            'io_ports': '3x Thunderbolt 4, MicroSD card reader v6.0, 3.5mm jack',
            'main_image': 'https://lh3.googleusercontent.com/aida-public/AB6AXuBsuoeSUW2DM1MaC40p_i10BQQ97r-X6pDc8fVUlOufiNBdMJ1R8SN4dgoCf0EO6dsT-oOe4xlY2O1w3jv8WeijYk7kIqj2Qts54E_YGOiEdFfPjtI3QvoHc7kj43SYNh_PFL0-4GK7H49BtU1TkhptO_9-aLNPXPKDOumdkKWd65V1h8OQzItt-sL2EJyRxhJnSB1jSpY--N-mgavWQsUHV1eu10MIoEL6GQ9p8AMeUib3-1EKkV4TDg',
            'rating': Decimal('4.7'),
            'review_count': 92,
            'description': 'Futuristic platinum silver aluminum ultrabook with seamless glass trackpad and touch function row.',
        },
        {
            'title': 'Razer Blade 16 Dual-Mode',
            'slug': 'razer-blade-16-dual-mode',
            'sku': 'RZR-BLD16-14900HX',
            'brand': brand_objs['Razer'],
            'category': cat_objs['Extreme Gaming'],
            'price': Decimal('298799.00'),
            'original_price': Decimal('323699.00'),
            'discount_percent': 8,
            'stock': 5,
            'is_featured': True,
            'is_hot_deal': False,
            'processor': 'Intel Core i9-14900HX',
            'gpu': 'RTX 4090 16GB GDDR6',
            'ram': '32GB DDR5 5600MHz',
            'storage': '2TB PCIe 4.0 NVMe',
            'display': '16-inch Dual-Mode Mini-LED UHD+ 120Hz / FHD+ 240Hz',
            'operating_system': 'Windows 11 Pro 64-bit',
            'chassis_dimensions': '35.5 x 24.4 x 2.19 cm, 2.45 kg',
            'battery_thermals': '95.2WHrs Li-ion, 330W GaN Charger',
            'io_ports': 'Thunderbolt 4, USB-C 3.2, 3x USB-A 3.2, HDMI 2.1, UHS-II SD',
            'main_image': 'https://lh3.googleusercontent.com/aida-public/AB6AXuAibln8Vs2g4QJgn50-_zcA52HGsvY4bR3KM9Wu5FXIXKOvQfE8Ox79vkzTH71ldyPww9JYkIbaEznJ-TmBeFHAeP8vXyMFM4sK4q8kGdslMQc2JR3URgkNW14Msfnv-bXpMt0Si5cAqEjP5j3SKnk0ykrYtxzA8ubmQ-qt-rLNXn3KlWX8YQwzPQvsK9jqx-nuwU6xSk6HnpCXmFEzdahAVxMqKaVTMKnr57zZFKHJ8-_FcnA04t7eYQ',
            'rating': Decimal('4.9'),
            'review_count': 165,
            'description': 'Anodized black aluminum gaming laptop featuring world first dual-mode Mini-LED display switching between ultra-high resolution and esports refresh rates.',
        },
        {
            'title': 'Lenovo Legion Pro 7i Gen 9',
            'slug': 'lenovo-legion-pro-7i-gen-9',
            'sku': 'LNV-LGN-P7I9-4080',
            'brand': brand_objs['Lenovo'],
            'category': cat_objs['Extreme Gaming'],
            'price': Decimal('161750.00'),
            'original_price': Decimal('207400.00'),
            'discount_percent': 22,
            'stock': 14,
            'is_featured': False,
            'is_hot_deal': True,
            'processor': 'Intel Core i9-14900HX',
            'gpu': 'RTX 4080 12GB GDDR6',
            'ram': '32GB DDR5 5600MHz',
            'storage': '1TB NVMe PCIe 4.0',
            'display': '16-inch 240Hz PureSight WQXGA',
            'operating_system': 'Windows 11 Home 64-bit',
            'chassis_dimensions': '36.3 x 26.2 x 2.59 cm, 2.80 kg',
            'battery_thermals': '99.9WHrs Li-ion, 330W Adapter, Coldfront Vapor Chamber',
            'io_ports': 'Thunderbolt 4, 4x USB-A 3.2, HDMI 2.1, RJ45 Ethernet, 3.5mm combo',
            'main_image': 'https://lh3.googleusercontent.com/aida-public/AB6AXuBBoDgnkFApfh6Jabkab7owyx2peu8BrF6FxcWmkNkw0ugw7-cbELxHnCRrDTneUqJwz168SnlpPr7e7KvpZGXkk9FpdyfpS3PZbd0l0ND6uJz8S94vefEjMugqrjY1wOMN_6z2GTJJVyJMnb8owAbhu6ytVu1tBOarTpaiX9WxXwd2JcwbjF-5vCqSEnp-xHAMyk0vIE-BHZhK95epD114u_ZKBHu1I5Hf15TbZ9mgBZXlRbogj5nsVg',
            'rating': Decimal('4.8'),
            'review_count': 140,
            'description': 'Pure esports competition machine powered by Lenovo AI Engine+ with LA2-Q chip for automated overclocking and Coldfront 5.0 vapor cooling.',
        }
    ]

    laptop_instances = {}
    for d in laptops_data:
        lap, _ = Laptop.objects.update_or_create(sku=d['sku'], defaults=d)
        laptop_instances[d['sku']] = lap
    print("[OK] Flagship Laptops Created")

    # 5. Reviews
    g16 = laptop_instances['ASUS-ROG-G16-2024']
    LaptopReview.objects.get_or_create(
        laptop=g16,
        author_name='Marcus K.',
        defaults={
            'role_title': 'Principal 3D Artist',
            'rating': 5,
            'comment': 'The 240Hz OLED panel is a revelation for Unreal Engine 5 viewport manipulation and color-accurate grading. CNC unibody flex is virtually zero.',
            'helpful_count': 42
        }
    )
    LaptopReview.objects.get_or_create(
        laptop=g16,
        author_name='Soren L.',
        defaults={
            'role_title': 'Machine Learning Engineer',
            'rating': 5,
            'comment': 'The 12GB VRAM on the 4080 is critical for local quantization of Llama-3 8B parameter models. Battery life in Silent/Eco Mode with the Core Ultra 9 reaches almost 8.5 hours.',
            'helpful_count': 29
        }
    )
    print("[OK] Hardware Reviews Attached")

    # 6. Sample Live Orders (Matching Stitch specs)
    cart1, _ = Cart.objects.get_or_create(user=customer_user, session_key='seed_session_alex')
    cart2, _ = Cart.objects.get_or_create(user=customer_user, session_key='seed_session_elena')

    # Active Order #LH-ORD-98421
    order1, _ = Order.objects.get_or_create(
        order_number='#LH-ORD-98421',
        defaults={
            'user': customer_user,
            'cart': cart1,
            'full_name': 'Alex Mercer',
            'email': 'alex.m@neurocraft.ai',
            'phone': '+1 (555) 019-8234',
            'country': 'United States',
            'street_address': '4820 Pike Street',
            'suite': 'Suite #14B',
            'city': 'Seattle',
            'state': 'WA',
            'zip_code': '98101',
            'delivery_method': 'Priority Air Express (Next Morning)',
            'delivery_fee': Decimal('29.00'),
            'tracking_id': 'FX-9920148201',
            'serial_number': 'SN: G16-992-KLA8',
            'estimated_delivery': 'Tomorrow by 4:30 PM',
            'payment_method': 'Apple Pay',
            'payment_status': 'Paid',
            'status': 'Dispatched (FedEx)',
            'subtotal': Decimal('2499.00'),
            'tax': Decimal('174.93'),
            'total_amount': Decimal('2702.93')
        }
    )
    if not order1.cart:
        order1.cart = cart1
        order1.save()

    OrderItem.objects.get_or_create(
        order=order1,
        laptop=g16,
        defaults={
            'price': Decimal('2499.00'),
            'quantity': 1,
            'selected_specs': 'Core Ultra 9 / RTX 4080 / 32GB RAM / 2TB SSD'
        }
    )

    # Order #LH-ORD-98420
    mbp = laptop_instances['APL-MBP16-M3X-48']
    order2, _ = Order.objects.get_or_create(
        order_number='#LH-ORD-98420',
        defaults={
            'user': customer_user,
            'cart': cart2,
            'full_name': 'Elena Rostova',
            'email': 'e.rostova@quantumnode.io',
            'phone': '+1 (415) 890-2391',
            'country': 'United States',
            'street_address': '742 Evergreen Silicon Parkway',
            'suite': 'Lab 9',
            'city': 'San Francisco',
            'state': 'CA',
            'zip_code': '94107',
            'delivery_method': 'Standard Insured Freight',
            'delivery_fee': Decimal('0.00'),
            'tracking_id': 'FX-8819201490',
            'serial_number': 'SN: AP-M3M-8819',
            'estimated_delivery': 'Delivered',
            'payment_method': 'UPI FastPay',
            'payment_status': 'Paid',
            'status': 'Delivered',
            'subtotal': Decimal('3599.00'),
            'tax': Decimal('251.93'),
            'total_amount': Decimal('3850.93')
        }
    )
    if not order2.cart:
        order2.cart = cart2
        order2.save()
    OrderItem.objects.get_or_create(
        order=order2,
        laptop=mbp,
        defaults={
            'price': Decimal('3599.00'),
            'quantity': 1,
            'selected_specs': 'M3 Max 16C / 40C GPU / 48GB / 1TB'
        }
    )

    print("[OK] Logistics Orders & Pipeline Populated")
    print("\n--- Seeding Complete Successfully! ---")
    print("Demo user accounts are ready; use the passwords configured in the environment.")

if __name__ == '__main__':
    seed()
