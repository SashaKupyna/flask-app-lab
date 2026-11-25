import unittest
from datetime import datetime, timedelta
from app import create_app, db
from app.models import User
from app.posts.models import Post, Tag


class PostTestCase(unittest.TestCase):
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

    def test_create_post(self):
        with self.app.app_context():
            u = User(username="author1", email="author1@test.com", password="pwd")
            t = Tag(name="Testing")
            db.session.add_all([u, t])
            db.session.commit()
            u_id = u.id
            t_id = t.id

            response = self.client.post(
                "/post/create",
                data={
                    "title": "My first post",
                    "content": "This is TDD with SQLAlchemy 2.0!",
                    "is_active": "y",
                    "category": "tech",
                    "author_id": str(u_id),
                    "tags": [str(t_id)],
                },
                follow_redirects=True,
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn("успішно додано".encode("utf-8"), response.data)
            self.assertIn(b"My first post", response.data)

            post = db.session.scalar(db.select(Post).where(Post.title == "My first post"))
            self.assertIsNotNone(post)
            self.assertEqual(post.content, "This is TDD with SQLAlchemy 2.0!")
            self.assertEqual(post.category, "tech")
            self.assertEqual(post.user.username, "author1")
            self.assertEqual(len(post.tags), 1)
            self.assertEqual(post.tags[0].name, "Testing")
            self.assertTrue(post.is_active)

    def test_create_post_with_session_user(self):
        with self.app.app_context():
            u = User(username="sasha", email="sasha@test.com", password="pwd")
            db.session.add(u)
            db.session.commit()

        with self.client.session_transaction() as sess:
            sess["user"] = "sasha"

        response = self.client.post(
            "/post/create",
            data={
                "title": "Session Author Post",
                "content": "Created by logged in user",
                "is_active": "y",
                "category": "news",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            post = db.session.scalar(
                db.select(Post).where(Post.title == "Session Author Post")
            )
            self.assertIsNotNone(post)
            self.assertEqual(post.user.username, "sasha")

    def test_list_posts(self):
        with self.app.app_context():
            now = datetime.now()
            p1 = Post(
                title="Older Post",
                content="First content",
                posted=now - timedelta(hours=2),
                category="news",
                is_active=True,
            )
            p2 = Post(
                title="Newer Post",
                content="Second content",
                posted=now,
                category="tech",
                is_active=True,
            )
            p3 = Post(
                title="Hidden Draft",
                content="Should not appear",
                posted=now,
                category="other",
                is_active=False,
            )
            db.session.add_all([p1, p2, p3])
            db.session.commit()

        response = self.client.get("/post")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Older Post", html)
        self.assertIn("Newer Post", html)
        self.assertNotIn("Hidden Draft", html)
        self.assertLess(html.index("Newer Post"), html.index("Older Post"))

    def test_view_post_detail(self):
        with self.app.app_context():
            u = User(username="admin", email="admin@test.com", password="pwd")
            post = Post(
                title="Detailed Post",
                content="Full article text here.",
                category="publication",
                user=u,
                is_active=True,
            )
            db.session.add_all([u, post])
            db.session.commit()
            post_id = post.id

        response = self.client.get(f"/post/{post_id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Detailed Post", response.data)
        self.assertIn(b"Full article text here.", response.data)
        self.assertIn(b"admin", response.data)

    def test_update_post(self):
        with self.app.app_context():
            u = User(username="editor", email="editor@test.com", password="pwd")
            t = Tag(name="UpdatedTag")
            post = Post(
                title="Original Title",
                content="Original Content",
                category="other",
                is_active=True,
            )
            db.session.add_all([u, t, post])
            db.session.commit()
            post_id = post.id
            u_id = u.id
            t_id = t.id

        get_resp = self.client.get(f"/post/{post_id}/update")
        self.assertEqual(get_resp.status_code, 200)
        self.assertIn(b"Original Title", get_resp.data)

        post_resp = self.client.post(
            f"/post/{post_id}/update",
            data={
                "title": "Updated Title",
                "content": "Updated Content",
                "is_active": "y",
                "category": "tech",
                "author_id": str(u_id),
                "tags": [str(t_id)],
                "publish_date": "2026-11-12T18:00",
            },
            follow_redirects=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertIn("успішно оновлено".encode("utf-8"), post_resp.data)
        self.assertIn(b"Updated Title", post_resp.data)

        with self.app.app_context():
            updated = db.session.get(Post, post_id)
            self.assertEqual(updated.title, "Updated Title")
            self.assertEqual(updated.content, "Updated Content")
            self.assertEqual(updated.category, "tech")
            self.assertEqual(updated.user.username, "editor")
            self.assertEqual(len(updated.tags), 1)
            self.assertEqual(updated.tags[0].name, "UpdatedTag")
            self.assertEqual(updated.posted, datetime(2026, 11, 12, 18, 0))

    def test_delete_post(self):
        with self.app.app_context():
            post = Post(
                title="Post To Delete",
                content="Delete me",
                category="news",
                is_active=True,
            )
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        confirm_resp = self.client.get(f"/post/{post_id}/delete")
        self.assertEqual(confirm_resp.status_code, 200)
        self.assertIn(b"Post To Delete", confirm_resp.data)

        delete_resp = self.client.post(f"/post/{post_id}/delete", follow_redirects=True)
        self.assertEqual(delete_resp.status_code, 200)
        self.assertIn("успішно видалено".encode("utf-8"), delete_resp.data)

        with self.app.app_context():
            deleted = db.session.get(Post, post_id)
            self.assertIsNone(deleted)

    def test_404_not_found(self):
        response = self.client.get("/post/99999")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"404", response.data)
        self.assertIn(b"Page Not Found", response.data)

    def test_create_post_invalid_data(self):
        response = self.client.post(
            "/post/create",
            data={
                "title": "A",
                "content": "",
                "category": "tech",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Помилка валідації".encode("utf-8"), response.data)

    def test_posts_static_assets(self):
        css_resp = self.client.get("/post/static/css/posts.css")
        self.assertEqual(css_resp.status_code, 200)
        self.assertIn(b"post-card", css_resp.data)
        css_resp.close()

        img_resp = self.client.get("/post/static/img/default.jpg")
        self.assertEqual(img_resp.status_code, 200)
        img_resp.close()

    def test_many_to_many_tags(self):
        with self.app.app_context():
            t1 = Tag(name="LifeStyle")
            t2 = Tag(name="Tech")
            p = Post(title="My Lifestyle Post", content="Some content")
            p.tags.append(t1)
            p.tags.append(t2)
            db.session.add_all([t1, t2, p])
            db.session.commit()

            fetched = db.session.scalar(db.select(Post).where(Post.title == "My Lifestyle Post"))
            self.assertEqual(len(fetched.tags), 2)
            self.assertIn("LifeStyle", [t.name for t in fetched.tags])
            self.assertIn("Tech", [t.name for t in fetched.tags])
            self.assertEqual(len(t1.posts), 1)
            self.assertEqual(t1.posts[0].title, "My Lifestyle Post")


if __name__ == "__main__":
    unittest.main()
