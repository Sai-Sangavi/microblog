import unittest
from datetime import datetime, timezone, timedelta
import sqlalchemy as sa
from flask import g
from app import create_app, db
from app.models import User, Post, Comment
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    ELASTICSEARCH_URL = None
    WTF_CSRF_ENABLED = False


def make_user(name="susan"):
    u = User(username=name, email=f"{name}@example.com")
    u.set_password("cat")
    db.session.add(u)
    db.session.commit()
    return u


def make_comment(post, user, body, ts=None):
    c = Comment(body=body, post=post, author=user)
    if ts is not None:
        c.timestamp = ts
    db.session.add(c)
    db.session.commit()
    return c


def count():
    return db.session.scalar(sa.select(sa.func.count(Comment.id)))


class CommentTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.user = make_user()
        self.post = Post(body="hello world", author=self.user)
        db.session.add(self.post)
        db.session.commit()
        self.url = f"/post/{self.post.id}"
        self.client = self.app.test_client()
        self.client.post("/auth/login", data={"username": "susan", "password": "cat"})

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def page(self, post=None):
        post = post or self.post
        return self.client.get(f"/post/{post.id}").get_data(as_text=True)

    def anon(self):
        # Flask-Login caches the signed-in user on `g`, which the shared app
        # context would leak into a signed-out client; clear it first.
        g.pop("_login_user", None)
        return self.app.test_client()

    def test_signed_in_comment_appears(self):
        r = self.client.post(self.url, data={"body": "Nice run"}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn("Nice run", r.get_data(as_text=True))
        self.assertEqual(count(), 1)

    def test_signed_out_has_no_form(self):
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertNotIn("<textarea", html)
        self.assertNotIn('name="body"', html)

    def test_signed_in_sees_form(self):
        html = self.page()
        self.assertIn("<textarea", html)
        self.assertIn("Post comment", html)

    def test_comments_are_listed(self):
        make_comment(self.post, self.user, "alpha text")
        make_comment(self.post, self.user, "beta text")
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertIn("alpha text", html)
        self.assertIn("beta text", html)

    def test_post_page_404_for_unknown_post(self):
        self.assertEqual(self.client.get("/post/999").status_code, 404)

    def test_top_level_comments_are_one_list(self):
        for i in range(3):
            make_comment(self.post, self.user, f"c{i}")
        html = self.page()
        self.assertEqual(html.count('<ol class="comment-list"'), 1)
        self.assertEqual(html.count('class="comment"'), 3)

    def test_comments_oldest_first(self):
        now = datetime.now(timezone.utc)
        make_comment(self.post, self.user, "third body", now)
        make_comment(self.post, self.user, "second body", now - timedelta(hours=1))
        make_comment(self.post, self.user, "first body", now - timedelta(hours=2))
        html = self.page()
        self.assertLess(html.index("first body"), html.index("second body"))
        self.assertLess(html.index("second body"), html.index("third body"))

    def test_same_timestamp_ordered_by_id(self):
        now = datetime.now(timezone.utc)
        make_comment(self.post, self.user, "same one", now)
        make_comment(self.post, self.user, "same two", now)
        html = self.page()
        self.assertLess(html.index("same one"), html.index("same two"))

    def test_empty_comment_rejected(self):
        for body in ("", "   "):
            r = self.client.post(self.url, data={"body": body})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(count(), 0)
            self.assertIn("Write something before you post.", r.get_data(as_text=True))

    def test_comment_of_exactly_1000_chars_is_saved(self):
        body = "a" * 1000
        r = self.client.post(self.url, data={"body": body}, follow_redirects=True)
        self.assertIn(body, r.get_data(as_text=True))
        self.assertEqual(count(), 1)

    def test_comment_of_1001_chars_is_rejected(self):
        body = "a" * 1001
        r = self.client.post(self.url, data={"body": body})
        self.assertEqual(count(), 0)
        html = r.get_data(as_text=True)
        self.assertIn("This comment is too long", html)
        self.assertIn(body, html)

    def test_signed_out_sees_login_prompt(self):
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertIn("Log in to comment", html)

    def test_signed_out_post_is_not_saved(self):
        r = self.anon().post(self.url, data={"body": "sneaky"})
        self.assertEqual(count(), 0)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/auth/login", r.headers["Location"])

    def test_login_prompt_links_to_sign_in(self):
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertRegex(html, r'<a href="/auth/login[^"]*">\s*Log in to comment')

    def test_comment_shows_author_timestamp_and_text(self):
        other = make_user("bobby")
        make_comment(self.post, other, "bobby says hi")
        html = self.page()
        row = html[html.index('class="comment"') :]
        self.assertIn("bobby", row)
        self.assertIn("bobby says hi", row)
        self.assertIn("data-timestamp", row)

    def test_comment_body_is_escaped(self):
        make_comment(self.post, self.user, "<script>alert(1)</script>")
        self.assertNotIn("<script>alert(1)</script>", self.page())

    def test_no_comments_message(self):
        self.assertIn("No comments yet", self.page())
        make_comment(self.post, self.user, "something")
        self.assertNotIn("No comments yet", self.page())


def make_reply(parent, user, body):
    c = Comment(body=body, post=parent.post, author=user, parent=parent)
    db.session.add(c)
    db.session.commit()
    return c


class ReplyTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.user = make_user()
        self.post = Post(body="hello world", author=self.user)
        db.session.add(self.post)
        db.session.commit()
        self.url = f"/post/{self.post.id}"
        self.client = self.app.test_client()
        self.client.post("/auth/login", data={"username": "susan", "password": "cat"})

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def page(self, query=""):
        return self.client.get(self.url + query).get_data(as_text=True)

    def anon(self):
        # Flask-Login caches the signed-in user on `g`; clear it first.
        g.pop("_login_user", None)
        return self.app.test_client()

    # AC1
    def test_signed_in_reply_is_added_under_comment(self):
        c = make_comment(self.post, self.user, "parent text")
        r = self.client.post(
            f"/comment/{c.id}/reply", data={"body": "my reply"}, follow_redirects=True
        )
        self.assertEqual(r.status_code, 200)
        reply = db.session.scalar(sa.select(Comment).where(Comment.body == "my reply"))
        self.assertEqual(reply.parent_id, c.id)
        self.assertEqual(reply.post_id, self.post.id)
        self.assertEqual(reply.user_id, self.user.id)
        html = r.get_data(as_text=True)
        self.assertIn("my reply", html)
        self.assertIn("Your reply is live", html)

    def test_empty_reply_rejected(self):
        c = make_comment(self.post, self.user, "parent text")
        r = self.client.post(f"/comment/{c.id}/reply", data={"body": ""})
        self.assertEqual(count(), 1)
        self.assertIn("Write something before you reply.", r.get_data(as_text=True))

    def test_long_reply_rejected_and_280_saved(self):
        c = make_comment(self.post, self.user, "parent text")
        r = self.client.post(f"/comment/{c.id}/reply", data={"body": "x" * 281})
        self.assertEqual(count(), 1)
        html = r.get_data(as_text=True)
        self.assertIn("Shorten it to 280 characters", html)
        self.assertIn("x" * 281, html)  # typed text is kept
        self.client.post(f"/comment/{c.id}/reply", data={"body": "y" * 280})
        self.assertEqual(count(), 2)

    def test_reply_body_is_escaped(self):
        c = make_comment(self.post, self.user, "parent text")
        self.client.post(f"/comment/{c.id}/reply", data={"body": "<b>hi</b>"})
        html = self.page()
        self.assertNotIn("<b>hi</b>", html)
        self.assertIn("&lt;b&gt;hi", html)

    def test_reply_to_missing_comment_is_404(self):
        r = self.client.post("/comment/999/reply", data={"body": "x"})
        self.assertEqual(r.status_code, 404)

    def test_composer_only_with_reply_to(self):
        c = make_comment(self.post, self.user, "parent text")
        self.assertNotIn("/reply", self.page())
        html = self.page(f"?reply_to={c.id}")
        self.assertIn(f'action="/comment/{c.id}/reply"', html)
        self.assertIn("Reply to susan", html)
        self.assertIn('maxlength="280"', html)

    # AC2
    def test_replies_grouped_under_their_comment(self):
        a = make_comment(self.post, self.user, "comment A")
        b = make_comment(self.post, self.user, "comment B")
        make_reply(a, self.user, "reply to A one")
        make_reply(b, self.user, "reply to B")
        make_reply(a, self.user, "reply to A two")
        html = self.page()
        a_block = html[html.index("comment A") : html.index("comment B")]
        self.assertIn("reply to A one", a_block)
        self.assertIn("reply to A two", a_block)
        self.assertLess(a_block.index("reply to A one"), a_block.index("reply to A two"))
        self.assertNotIn("reply to B", a_block)
        self.assertEqual(html.count('class="comment"'), 2)

    def test_old_comment_is_top_level_without_replies(self):
        c = make_comment(self.post, self.user, "old")
        self.assertIsNone(c.parent_id)
        self.assertEqual(c.replies, [])
        html = self.page()
        self.assertIn("old", html)
        self.assertIn("No replies yet", html)

    # AC3
    def test_signed_out_reply_is_not_saved(self):
        c = make_comment(self.post, self.user, "parent text")
        r = self.anon().post(f"/comment/{c.id}/reply", data={"body": "sneaky"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/auth/login", r.headers["Location"])
        self.assertEqual(count(), 1)

    def test_signed_out_reply_prompt_has_no_textarea(self):
        c = make_comment(self.post, self.user, "parent text")
        html = self.anon().get(f"{self.url}?reply_to={c.id}").get_data(as_text=True)
        self.assertIn("Sign in to reply to", html)
        self.assertIn("/auth/login", html)
        self.assertNotIn("<textarea", html)

    def test_signed_out_sees_visitor_notice(self):
        make_comment(self.post, self.user, "parent text")
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertIn("browsing as a visitor", html)

    # AC4
    def test_signed_out_sees_replies(self):
        c = make_comment(self.post, self.user, "parent text")
        make_reply(c, self.user, "visible reply")
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertIn("visible reply", html)
        self.assertIn("Replies to", html)

    # AC5
    def test_reply_has_no_reply_option(self):
        c = make_comment(self.post, self.user, "parent text")
        r1 = make_reply(c, self.user, "child reply")
        html = self.page()
        reply_html = html[html.index('class="reply"') :]
        self.assertNotIn("reply_to=", reply_html)
        self.assertNotIn(f"/comment/{r1.id}/reply", html)
        self.assertNotIn(f"/comment/{r1.id}/reply", self.page(f"?reply_to={r1.id}"))

    def test_reply_to_a_reply_is_rejected(self):
        c = make_comment(self.post, self.user, "parent text")
        r1 = make_reply(c, self.user, "child reply")
        r = self.client.post(f"/comment/{r1.id}/reply", data={"body": "grandchild"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(count(), 2)


if __name__ == "__main__":
    unittest.main()
