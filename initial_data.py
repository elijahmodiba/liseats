from core.models import Category, Product

categories = [
    Category(name='Chips', slug='chips',
             description='Crispy fried potato chips in various sizes and flavors',
             display_order=1),

    Category(name='Wings', slug='wings',
             description='Juicy chicken wings with different sauces',
             display_order=2),

    Category(name='Kotas', slug='kotas',
             description='South African street food - hollowed out bread filled with curry',
             display_order=3),

    Category(name='Burgers', slug='burgers',
             description='Classic and specialty burgers',
             display_order=4),

    Category(name='Drinks', slug='drinks',
             description='Soft drinks and beverages',
             display_order=5),

    Category(name='Desserts', slug='desserts',
             description='Sweet treats and desserts',
             display_order=6),
]

Category.objects.bulk_create(categories)

categories = {c.slug: c for c in Category.objects.all()}

products = [
    Product(name='Regular Chips', category=categories['chips'],
            description='Classic salted potato chips',
            ingredients='Potatoes, vegetable oil, salt',
            calories=300, size='S', price=2.00,
            is_available=True, preparation_time=10),

    Product(name='Regular Chips', category=categories['chips'],
            description='Classic salted potato chips',
            ingredients='Potatoes, vegetable oil, salt',
            calories=450, size='M', price=3.00,
            is_available=True, preparation_time=10),

    Product(name='Regular Chips', category=categories['chips'],
            description='Classic salted potato chips',
            ingredients='Potatoes, vegetable oil, salt',
            calories=600, size='L', price=4.00,
            is_available=True, preparation_time=10),

    Product(name='Cheesy Chips', category=categories['chips'],
            description='Chips topped with melted cheese',
            ingredients='Potatoes, vegetable oil, cheese sauce',
            calories=450, size='S', price=3.00,
            is_available=True, preparation_time=12),

    Product(name='Cheesy Chips', category=categories['chips'],
            description='Chips topped with melted cheese',
            ingredients='Potatoes, vegetable oil, cheese sauce',
            calories=600, size='M', price=4.00,
            is_available=True, preparation_time=12),

    Product(name='Cheesy Chips', category=categories['chips'],
            description='Chips topped with melted cheese',
            ingredients='Potatoes, vegetable oil, cheese sauce',
            calories=800, size='L', price=5.00,
            is_available=True, preparation_time=12),

    Product(name='Buffalo Wings', category=categories['wings'],
            description='Spicy buffalo sauce coated wings',
            ingredients='Chicken wings, buffalo sauce, butter',
            calories=350, size='5P', price=5.00,
            is_available=True, preparation_time=15),

    Product(name='Buffalo Wings', category=categories['wings'],
            description='Spicy buffalo sauce coated wings',
            ingredients='Chicken wings, buffalo sauce, butter',
            calories=700, size='10P', price=8.00,
            is_available=True, preparation_time=15),

    Product(name='Buffalo Wings', category=categories['wings'],
            description='Spicy buffalo sauce coated wings',
            ingredients='Chicken wings, buffalo sauce, butter',
            calories=1400, size='20P', price=12.00,
            is_available=True, preparation_time=15),

    Product(name='BBQ Wings', category=categories['wings'],
            description='Sweet and tangy BBQ wings',
            ingredients='Chicken wings, BBQ sauce',
            calories=350, size='5P', price=5.00,
            is_available=True, preparation_time=15),

    Product(name='BBQ Wings', category=categories['wings'],
            description='Sweet and tangy BBQ wings',
            ingredients='Chicken wings, BBQ sauce',
            calories=700, size='10P', price=8.00,
            is_available=True, preparation_time=15),

    Product(name='BBQ Wings', category=categories['wings'],
            description='Sweet and tangy BBQ wings',
            ingredients='Chicken wings, BBQ sauce',
            calories=1400, size='20P', price=12.00,
            is_available=True, preparation_time=15),

    Product(name='Classic Kota', category=categories['kotas'],
            description='Bread filled with chips, cheese and polony',
            ingredients='Bread, chips, cheese, polony, atchar',
            calories=800, size='M', price=6.00,
            is_available=True, preparation_time=20),

    Product(name='Deluxe Kota', category=categories['kotas'],
            description='Bread filled with chips, cheese, russian and egg',
            ingredients='Bread, chips, cheese, russian, egg, atchar',
            calories=1000, size='L', price=8.00,
            is_available=True, preparation_time=20),

    Product(name='Chicken Burger', category=categories['burgers'],
            description='Crispy chicken fillet burger',
            ingredients='Burger bun, chicken fillet, lettuce, tomato, mayo',
            calories=550, size='M', price=7.00,
            is_available=True, preparation_time=15),

    Product(name='Beef Burger', category=categories['burgers'],
            description='Juicy beef patty burger',
            ingredients='Burger bun, beef patty, cheese, lettuce, tomato, onion',
            calories=650, size='M', price=8.00,
            is_available=True, preparation_time=15),

    Product(name='Coca-Cola', category=categories['drinks'],
            description='Classic Coca-Cola soft drink',
            ingredients='Carbonated water, sugar, caramel color, phosphoric acid',
            calories=140, size='S', price=1.50,
            is_available=True, preparation_time=2),

    Product(name='Coca-Cola', category=categories['drinks'],
            description='Classic Coca-Cola soft drink',
            ingredients='Carbonated water, sugar, caramel color, phosphoric acid',
            calories=200, size='M', price=2.00,
            is_available=True, preparation_time=2),

    Product(name='Coca-Cola', category=categories['drinks'],
            description='Classic Coca-Cola soft drink',
            ingredients='Carbonated water, sugar, caramel color, phosphoric acid',
            calories=300, size='L', price=2.50,
            is_available=True, preparation_time=2),

    Product(name='Ice Cream', category=categories['desserts'],
            description='Vanilla ice cream cone',
            ingredients='Milk, cream, sugar, vanilla extract',
            calories=200, size='S', price=2.00,
            is_available=True, preparation_time=5),

    Product(name='Ice Cream', category=categories['desserts'],
            description='Vanilla ice cream cone',
            ingredients='Milk, cream, sugar, vanilla extract',
            calories=300, size='M', price=3.00,
            is_available=True, preparation_time=5),

    Product(name='Ice Cream', category=categories['desserts'],
            description='Vanilla ice cream cone',
            ingredients='Milk, cream, sugar, vanilla extract',
            calories=400, size='L', price=4.00,
            is_available=True, preparation_time=5),
]

Product.objects.bulk_create(products)
