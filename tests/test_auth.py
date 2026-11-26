import unittest
from app import create_app, db
from app.models import User


class AuthTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
            user = User(username="testuser", email="testuser@example.com")
            user.hash_password("secret123")
            db.session.add(user)
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def test_views_render(self):
        res_register = self.client.get("/users/register")
        self.assertEqual(res_register.status_code, 200)
        self.assertIn("Реєстрація", res_register.text)

        res_login = self.client.get("/users/login")
        self.assertEqual(res_login.status_code, 200)
        self.assertIn("ВХІД", res_login.text)

    def test_register_user_success(self):
        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123",
            "confirm_password": "password123",
        }
        response = self.client.post("/users/register", data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Account created for newuser!", response.text)

        with self.app.app_context():
            user = db.session.scalar(db.select(User).where(User.username == "newuser"))
            self.assertIsNotNone(user)
            self.assertEqual(user.email, "newuser@example.com")
            self.assertNotEqual(user.password, "password123")
            self.assertTrue(user.check_password("password123"))

    def test_register_duplicate_username_and_email(self):
        data = {
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "password123",
            "confirm_password": "password123",
        }
        response = self.client.post("/users/register", data=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Користувач з таким іменем вже існує.", response.text)
        self.assertIn("Користувач з таким емейлом вже існує.", response.text)

    def test_login_and_logout(self):
        data = {"email": "testuser@example.com", "password": "secret123"}
        login_res = self.client.post("/users/login", data=data, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn("Welcome, testuser!", login_res.text)

        account_res = self.client.get("/users/account")
        self.assertEqual(account_res.status_code, 200)
        self.assertIn("testuser@example.com", account_res.text)

        logout_res = self.client.get("/users/logout", follow_redirects=True)
        self.assertEqual(logout_res.status_code, 200)
        self.assertIn("успішно вийшли", logout_res.text)

        protected_res = self.client.get("/users/account")
        self.assertEqual(protected_res.status_code, 302)
        self.assertIn("/users/login", protected_res.headers["Location"])

    def test_login_invalid_password(self):
        data = {"email": "testuser@example.com", "password": "wrongpassword"}
        response = self.client.post("/users/login", data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Неправильний логін/email або пароль!", response.text)

    def test_users_list_protected(self):
        res_unauth = self.client.get("/users/users")
        self.assertEqual(res_unauth.status_code, 302)
        self.assertIn("/users/login", res_unauth.headers["Location"])

        data = {"email": "testuser@example.com", "password": "secret123"}
        self.client.post("/users/login", data=data, follow_redirects=True)
        res_auth = self.client.get("/users/users")
        self.assertEqual(res_auth.status_code, 200)
        self.assertIn("Users List", res_auth.text)
        self.assertIn("testuser", res_auth.text)


if __name__ == "__main__":
    unittest.main()
