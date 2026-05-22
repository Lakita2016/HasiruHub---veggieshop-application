"""Seed the database with sample categories and products.

Run:  python seed.py
"""
from app import create_app, db
from app.models.user import User
from app.models.product import Category, Product

SAMPLE_CATEGORIES = [
    ("Leafy Vegetables", "leafy-vegetables", "vegetable"),
    ("Root Vegetables", "root-vegetables", "vegetable"),
    ("Everyday Vegetables", "everyday-vegetables", "vegetable"),
    ("Seasonal Fruits", "seasonal-fruits", "fruit"),
    ("Exotic Fruits", "exotic-fruits", "fruit"),
    ("Citrus Fruits", "citrus-fruits", "fruit"),
]

SAMPLE_PRODUCTS = [
    # (name, slug, category_slug, price, stock, image, description, rating)
    ("Spinach", "spinach", "leafy-vegetables", 40, 25,
     "https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=600",
     "Fresh green spinach, rich in iron and vitamins.", 4.5),
    ("Coriander", "coriander", "leafy-vegetables", 20, 30,
     "https://images.unsplash.com/photo-1615485925600-97237c4fc1ec?w=600",
     "Aromatic coriander leaves, freshly picked.", 4.3),
    ("Methi (Fenugreek)", "methi", "leafy-vegetables", 30, 18,
     "https://images.unsplash.com/photo-1611174743420-3d7df880ce32?w=600",
     "Tender fenugreek leaves, perfect for parathas.", 4.4),
    ("Lettuce", "lettuce", "leafy-vegetables", 80, 12,
     "https://images.unsplash.com/photo-1622205313162-be1d5712a43f?w=600",
     "Crisp iceberg lettuce for salads.", 4.2),

    ("Potato", "potato", "root-vegetables", 25, 100,
     "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=600",
     "Farm-fresh potatoes, all-purpose.", 4.6),
    ("Onion", "onion", "root-vegetables", 35, 80,
     "https://images.unsplash.com/photo-1620574387735-3624d75b2dbc?w=600",
     "Premium quality red onions.", 4.5),
    ("Carrot", "carrot", "root-vegetables", 50, 45,
     "https://images.unsplash.com/photo-1582515073490-39981397c445?w=600",
     "Sweet and crunchy orange carrots.", 4.7),
    ("Beetroot", "beetroot", "root-vegetables", 45, 30,
     "https://images.unsplash.com/photo-1593105544559-ecb03bf76f82?w=600",
     "Deep red beetroots, great for juicing.", 4.3),
    ("Ginger", "ginger", "root-vegetables", 120, 20,
     "https://images.unsplash.com/photo-1599909533730-9ce0a8b69d10?w=600",
     "Fresh ginger root with a strong aroma.", 4.6),

    ("Tomato", "tomato", "everyday-vegetables", 30, 60,
     "https://images.unsplash.com/photo-1546470427-e26264be0b0d?w=600",
     "Juicy red tomatoes, ripe and fresh.", 4.5),
    ("Capsicum", "capsicum", "everyday-vegetables", 60, 35,
     "https://images.unsplash.com/photo-1525607551316-4a8e8d04d6e4?w=600",
     "Green capsicum, crunchy and flavorful.", 4.4),
    ("Cauliflower", "cauliflower", "everyday-vegetables", 40, 25,
     "https://images.unsplash.com/photo-1568584711271-6c929fb49b60?w=600",
     "Fresh cauliflower heads, snow white.", 4.3),
    ("Cabbage", "cabbage", "everyday-vegetables", 25, 40,
     "https://images.unsplash.com/photo-1551888419-7b7a520fe0ca?w=600",
     "Fresh green cabbage.", 4.2),
    ("Brinjal", "brinjal", "everyday-vegetables", 35, 28,
     "https://images.unsplash.com/photo-1659261200833-ec8761558af7?w=600",
     "Glossy purple brinjals.", 4.1),
    ("Cucumber", "cucumber", "everyday-vegetables", 30, 50,
     "https://images.unsplash.com/photo-1604977042946-1eecc30f269a?w=600",
     "Cool, crunchy cucumbers.", 4.4),

    ("Mango", "mango", "seasonal-fruits", 150, 40,
     "https://images.unsplash.com/photo-1605027990121-cbae9e0642db?w=600",
     "King of fruits — sweet Alphonso mangoes.", 4.9),
    ("Watermelon", "watermelon", "seasonal-fruits", 25, 35,
     "https://images.unsplash.com/photo-1587049352846-4a222e784d38?w=600",
     "Juicy red watermelons for summer.", 4.6),
    ("Guava", "guava", "seasonal-fruits", 80, 22,
     "https://images.unsplash.com/photo-1536511132770-e5058c7e8c46?w=600",
     "Sweet guavas, rich in vitamin C.", 4.4),
    ("Papaya", "papaya", "seasonal-fruits", 50, 18,
     "https://images.unsplash.com/photo-1617112848923-cc2234396a8d?w=600",
     "Ripe papayas, great for digestion.", 4.3),

    ("Apple", "apple", "exotic-fruits", 180, 50,
     "https://images.unsplash.com/photo-1568702846914-96b305d2aaeb?w=600",
     "Crisp Kashmiri apples.", 4.7),
    ("Kiwi", "kiwi", "exotic-fruits", 250, 20,
     "https://images.unsplash.com/photo-1585059895524-72359e06133a?w=600",
     "Tangy New Zealand kiwifruit.", 4.6),
    ("Dragon Fruit", "dragon-fruit", "exotic-fruits", 300, 15,
     "https://images.unsplash.com/photo-1527325678964-54921661f888?w=600",
     "Vibrant pink dragon fruit.", 4.5),
    ("Avocado", "avocado", "exotic-fruits", 350, 12,
     "https://images.unsplash.com/photo-1601039641847-7857b994d704?w=600",
     "Creamy ripe avocados.", 4.7),
    ("Blueberry", "blueberry", "exotic-fruits", 500, 8,
     "https://images.unsplash.com/photo-1498557850523-fd3d118b962e?w=600",
     "Antioxidant-packed blueberries.", 4.8),

    ("Orange", "orange", "citrus-fruits", 90, 45,
     "https://images.unsplash.com/photo-1547514701-42782101795e?w=600",
     "Sweet juicy oranges, vitamin C boost.", 4.6),
    ("Lemon", "lemon", "citrus-fruits", 60, 60,
     "https://images.unsplash.com/photo-1582287014914-1db836e23e62?w=600",
     "Tangy fresh lemons.", 4.5),
    ("Sweet Lime", "sweet-lime", "citrus-fruits", 70, 30,
     "https://images.unsplash.com/photo-1591291621060-89264e0a3030?w=600",
     "Refreshing mosambi for juicing.", 4.4),
    ("Grapefruit", "grapefruit", "citrus-fruits", 110, 18,
     "https://images.unsplash.com/photo-1610917040803-1fccf9623064?w=600",
     "Pink grapefruit, sweet and tangy.", 4.3),
]


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()

        # Categories
        cat_by_slug = {}
        for name, slug, kind in SAMPLE_CATEGORIES:
            cat = Category.query.filter_by(slug=slug).first()
            if not cat:
                cat = Category(name=name, slug=slug, kind=kind)
                db.session.add(cat)
            cat_by_slug[slug] = cat
        db.session.commit()

        # Products
        for name, slug, cat_slug, price, stock, image, desc, rating in SAMPLE_PRODUCTS:
            existing = Product.query.filter_by(slug=slug).first()
            if existing:
                continue
            p = Product(
                name=name,
                slug=slug,
                category_id=cat_by_slug[cat_slug].id,
                price_per_kg=price,
                stock_kg=stock,
                image_url=image,
                description=desc,
                rating=rating,
                is_active=True,
            )
            db.session.add(p)
        db.session.commit()

        # Ensure default admin exists
        admin_email = app.config["ADMIN_EMAIL"]
        admin = User.query.filter_by(email=admin_email).first()
        if not admin:
            admin = User(
                name="Admin",
                email=admin_email,
                phone="0000000000",
                is_admin=True,
            )
            admin.set_password(app.config["ADMIN_PASSWORD"])
            db.session.add(admin)
            db.session.commit()
            print(f"Admin created: {admin_email}")
        else:
            print(f"Admin already exists: {admin_email}")

        print(f"Seeded {Category.query.count()} categories, "
              f"{Product.query.count()} products.")


if __name__ == "__main__":
    seed()
