import unittest
from app import create_app, db
from app.products.models import Category, Product


class ProductModelsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def test_category_product_relationship(self):
        with self.app.app_context():
            cat = Category(name="Electronics")
            p1 = Product(name="MacBook", price=1200.0, category=cat)
            p2 = Product(name="iPad", price=600.0, active=False, category=cat)
            db.session.add_all([cat, p1, p2])
            db.session.commit()

            fetched_cat = db.session.scalar(
                db.select(Category).where(Category.name == "Electronics")
            )
            self.assertIsNotNone(fetched_cat)
            self.assertEqual(len(fetched_cat.products), 2)
            self.assertEqual(p1.category.name, "Electronics")
            self.assertTrue(p1.active)
            self.assertFalse(p2.active)
            self.assertIsNotNone(p1.created_at)
            self.assertEqual(repr(p1), "<Product MacBook - $1200.0>")


if __name__ == "__main__":
    unittest.main()
