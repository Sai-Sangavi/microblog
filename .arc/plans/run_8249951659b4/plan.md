summary: |
  Add one level of threaded replies under a comment on the post page (`/post/<id>`). A reply is a `Comment` row with a nullable self-referencing `parent_id`; top-level comments keep `parent_id = NULL`, so every existing comment stays valid. Each top-level comment shows a Reply link; for a signed-in member it opens an inline composer (server-rendered, `?reply_to=<id>`) and a new `POST /comment/<id>/reply` route saves the reply. Replies render grouped and indented under their parent, for everyone including signed-out visitors (design "Post comments" screen, states default and signed-out). Replies carry no Reply control, and the server rejects a reply to a reply. A signed-out visitor who tries to reply gets a sign-in prompt, and a direct POST is redirected to login with nothing saved.
scope:
  - description: |
      Model + migration. Add to `Comment` in `app/models.py`:
      ```python
      parent_id: so.Mapped[Optional[int]] = so.mapped_column(sa.ForeignKey("comment.id"), index=True)
      parent: so.Mapped[Optional["Comment"]] = so.relationship(
          back_populates="replies", remote_side=[id])
      replies: so.Mapped[list["Comment"]] = so.relationship(
          back_populates="parent", order_by="Comment.timestamp, Comment.id")
      ```
      New Alembic revision `migrations/versions/d4f6a8c0e1b3_comment_replies.py` with `down_revision = "c3e5a7b9d1f2"` (the current head, verify with `flask db heads`): in `op.batch_alter_table("comment")` add nullable `parent_id`, the FK to `comment.id` (named, so the downgrade can drop it) and index `ix_comment_parent_id`; the downgrade drops index, FK and column in a batch (SQLite-safe, like `b2d4f6a8c0e1_comments.py`).
    files:
      - app/models.py
      - migrations/versions/d4f6a8c0e1b3_comment_replies.py
    rationale: |
      A nullable self-FK is the smallest change that groups replies under the comment they answer; old rows need no backfill. Other importers of `app/models.py` (app/api/auth.py, app/api/users.py, app/auth/forms.py, app/auth/routes.py, app/tasks.py, app/email.py, app/projects/forms.py, microblog.py, tests.py) use `User`, `Message`, `Environment` and the like; only `Comment` gains an optional column and two relationships, so they are unchanged and stay correct.
  - description: |
      Form. Add `ReplyForm(FlaskForm)` next to `CommentForm` in `app/main/forms.py`: `body = TextAreaField(_l("Reply"), validators=[DataRequired(message=_l("Write something before you reply.")), Length(max=280, message=_l("This reply is too long. Shorten it to 280 characters to reply."))])` and `submit = SubmitField(_l("Reply"))`. The 280 limit is the design's field hint ("Up to 280 characters", textarea `maxlength="280"`).
    files:
      - app/main/forms.py
    rationale: |
      Separate form so the existing comment form's messages and 1000-character limit are untouched. The button names the action with a verb (voice guideline). Only a class is added; `EmptyForm`, used by app/projects/routes.py, is not touched, so that file is unchanged.
  - description: |
      Routes in `app/main/routes.py`.
      (1) `post(id)`: read `reply_to = request.args.get("reply_to", type=int)`; pass `reply_to` and `reply_form=ReplyForm()` to the template; load top-level comments only:
      ```python
      comments = db.session.scalars(
          post.comments.select().where(Comment.parent_id.is_(None))
          .order_by(Comment.timestamp.asc(), Comment.id.asc())).all()
      ```
      Keep the heading count `Comments (N)` as top-level comments.
      (2) New view, with the authentication check explicit and before any write:
      ```python
      @bp.route("/comment/<int:id>/reply", methods=["POST"])
      def reply(id):
          parent = db.get_or_404(Comment, id)
          if not current_user.is_authenticated:
              return current_app.login_manager.unauthorized()
          if parent.parent_id is not None:
              abort(400)  # one level only
          form = ReplyForm()
          if form.validate_on_submit():
              db.session.add(Comment(body=form.body.data, post=parent.post,
                                     author=current_user, parent=parent))
              db.session.commit()
              flash(_("Your reply is live"), "toast")
              return redirect(url_for("main.post", id=parent.post_id) + f"#comment-{parent.id}")
          # invalid: re-render the post page with this composer open, error shown, text kept
          return render_template("post.html", title=_("Post"), post=parent.post,
                                 form=CommentForm(), reply_form=form,
                                 reply_to=parent.id,
                                 comments=top_level_comments(parent.post)), 200
      ```
      Add a small helper `top_level_comments(post)` shared by both views, and import `abort` from flask if it is not already imported.
    files:
      - app/main/routes.py
    rationale: |
      Mirrors the existing `post()` pattern (explicit authentication check, `unauthorized()` redirect to login, flash then redirect). The success toast uses the existing `flash(..., "toast")` path that `base.html` renders as a self-dismissing `.toast`. Only `post()` is edited and `reply()` added; `index` and the other views are untouched. Files that only share names (app/auth/routes.py, app/search.py, app/src/web_ui/__init__.py, app/tasks.py, app/translate.py, app/cli.py, and the old migrations migrations/versions/2b017edaa91f_add_language_to_posts.py, migrations/versions/780739b227a7_posts_table.py, migrations/versions/b2d4f6a8c0e1_comments.py, migrations/versions/c3e5a7b9d1f2_post_video.py, migrations/versions/d049de007ccf_private_messages.py, migrations/versions/f7ac3d27bb1d_notifications.py) use their own `index`, `post`, `messages` or `notifications` symbols or table names, not these views, and are unchanged (applied migrations are never edited).
  - description: |
      Templates, following the approved "Post comments" screen. In `app/templates/_comment.html`: give the `<li class="comment">` an id `comment-{{ comment.id }}` (keep the class exactly `comment`); after the body add `<div class="c-actions cluster">` holding a `btn btn-ghost btn-sm` link "Reply" to `url_for('main.post', id=post.id, reply_to=comment.id) ~ '#reply-' ~ comment.id` (same link signed in or out) and muted text "N replies", "1 reply" or "No replies yet" via `ngettext`/`_()` (never assembled from fragments). When `reply_to == comment.id`: signed in, render `<form class="composer stack-sm" id="reply-{{ comment.id }}" method="post" action="{{ url_for('main.reply', id=comment.id) }}">` with `reply_form.hidden_tag()`, a `.field` with a visible label `_('Reply to %(name)s', name=comment.author.username)`, the `.textarea` (`is-invalid` and `aria-invalid` on error, `maxlength="280"`, `aria-describedby` hint and error), `.field-hint` "Up to 280 characters.", `.field-error` with `role="alert"`, and a `.cluster` of `btn btn-primary btn-sm` "Reply" plus `btn btn-secondary btn-sm` "Cancel" (a link back to the post); signed out, render `<div class="signin-prompt alert alert-info" role="status">` "Sign in to reply to {name}." with a `btn btn-primary btn-sm` "Sign in" link to `url_for('auth.login', next=request.path)`. Then, when `comment.replies`, a nested `<ol class="reply-list" aria-label="Replies to {name}">` including a new `app/templates/_reply.html` per reply: `<li class="reply" id="comment-{{ reply.id }}">` with the `.avatar-sm` initials, the username, `moment(reply.timestamp).fromNow()` and `<p class="c-body">{{ reply.body }}</p>`, and NO Reply control (AC5).
      In `app/templates/post.html`: pass through the new variables, keep the single `<ol class="comment-list">`, and, for signed-out visitors, add the design's notice `<div class="alert alert-info" role="status">` "You're browsing as a visitor. Sign in to reply to a comment." above the list when there is at least one comment. Every visible string is wrapped in `_()`.
    files:
      - app/templates/_comment.html
      - app/templates/_reply.html
      - app/templates/post.html
    rationale: |
      Server-rendered reply flow: no JavaScript, works signed out, and keeps validation errors on the same composer. It reproduces the design's default and signed-out states (replies indented under the comment, one level, inline composer, inline sign-in prompt, visitor notice). Replies are outside any authentication condition, so signed-out visitors see them (AC4).
  - description: |
      Styles. Append to `app/static/comments.css` (already linked by `post.html`; `tokens.css` and `prototype-utils.css` are loaded by `app/templates/base.html` lines 16 and 17, so no loading step is needed). Classes `.btn`, `.btn-ghost`, `.btn-primary`, `.btn-secondary`, `.btn-sm`, `.field`, `.field-hint`, `.field-error`, `.textarea`, `.alert`, `.alert-info`, `.cluster`, `.stack-sm`, `.avatar-sm` come from `design-system/prototype-utils.css` as served at `static/design-system/prototype-utils.css`; the builder greps that file to confirm each exists before using it. New app classes, tokens only, copied from the design's inline style: `.reply-list` (list-style none; margin 0; margin-top `--space-3`; margin-inline-start `--space-3`; padding-inline-start `--space-3`; border-inline-start `--border-width-strong` solid `--color-border`; flex column, gap `--space-3`), `.reply` (background `--color-bg-subtle`; border-radius `--radius-md`; padding `--space-3`), `.reply p` (`overflow-wrap: anywhere; white-space: pre-wrap`), `.composer` and `.signin-prompt` (margin-top `--space-3`), `.composer` also margin-inline-start `--space-3`, `.c-actions` (margin-top `--space-2`). Light theme only, no literals.
    files:
      - app/static/comments.css
    rationale: Only the thread indentation, reply surface and spacing are new; everything else reuses the design system's classes.
  - description: |
      Tests, written first, in `test_comments.py` (the existing unittest module, picked up by `python3 -m unittest discover -s . -p 'test_*.py'`): add a `ReplyTests` class reusing `TestConfig`, `make_user`, `make_comment`, plus a local `make_reply(parent, user, body)` that builds `Comment(body=body, post=parent.post, author=user, parent=parent)`. Update `CommentTests.test_comments_are_one_flat_list`: rename it `test_top_level_comments_are_one_list` and remove only its `assertNotIn("parent_id", Comment.__table__.columns)` line, since this story deliberately ends the flat-only rule.
    files:
      - test_comments.py
    rationale: The helper `count()` in this file is test-local (app/tasks.py has an unrelated name match) and stays unchanged. The `parent_id` assertion is the only existing one this story contradicts; the other count assertions stay valid because replies use `class="reply"` and `<ol class="reply-list"`.
tests:
  - |
    AC1 signed-in reply is added under the comment. Write first (fails: no route, no column):
    ```python
    def test_signed_in_reply_is_added_under_comment(self):
        c = make_comment(self.post, self.user, "parent text")
        r = self.client.post(f"/comment/{c.id}/reply", data={"body": "my reply"}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        reply = db.session.scalar(sa.select(Comment).where(Comment.body == "my reply"))
        self.assertEqual(reply.parent_id, c.id)
        self.assertEqual(reply.post_id, self.post.id)
        self.assertEqual(reply.user_id, self.user.id)
        html = r.get_data(as_text=True)
        self.assertIn("my reply", html)
        self.assertIn("Your reply is live", html)
    ```
    Also: empty and 281-character replies are rejected (`count()` unchanged, "Write something before you reply." and "Shorten it to 280 characters" shown, typed text kept); exactly 280 characters is saved; a reply body is HTML-escaped; `/comment/999/reply` returns 404; a signed-in `GET /post/<id>?reply_to=<comment id>` contains `<textarea` inside a form whose action is `/comment/<id>/reply`, and without `reply_to` there is no reply textarea.
  - |
    AC2 replies grouped under the comment they answer, oldest first:
    ```python
    def test_replies_grouped_under_their_comment(self):
        a = make_comment(self.post, self.user, "comment A")
        b = make_comment(self.post, self.user, "comment B")
        make_reply(a, self.user, "reply to A one")
        make_reply(b, self.user, "reply to B")
        make_reply(a, self.user, "reply to A two")
        html = self.page()
        a_block = html[html.index("comment A"):html.index("comment B")]
        self.assertIn("reply to A one", a_block)
        self.assertIn("reply to A two", a_block)
        self.assertLess(a_block.index("reply to A one"), a_block.index("reply to A two"))
        self.assertNotIn("reply to B", a_block)
        self.assertEqual(html.count('class="comment"'), 2)
    ```
    Existing-data check for the migration: a comment created without a parent has `parent_id is None`, renders as top-level with "No replies yet", and `parent.replies` returns replies in timestamp, id order.
  - |
    AC3 signed-out reply attempt adds nothing:
    ```python
    def test_signed_out_reply_is_not_saved(self):
        c = make_comment(self.post, self.user, "parent text")
        r = self.anon().post(f"/comment/{c.id}/reply", data={"body": "sneaky"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/auth/login", r.headers["Location"])
        self.assertEqual(count(), 1)
    ```
    Plus: signed-out `GET /post/<id>?reply_to=<c.id>` shows "Sign in to reply to" with a link to `/auth/login` and contains no `<textarea`; the signed-out page shows the visitor notice.
  - |
    AC4 signed-out visitor sees replies:
    ```python
    def test_signed_out_sees_replies(self):
        c = make_comment(self.post, self.user, "parent text")
        make_reply(c, self.user, "visible reply")
        html = self.anon().get(self.url).get_data(as_text=True)
        self.assertIn("visible reply", html)
        self.assertIn("Replies to", html)
    ```
  - |
    AC5 no reply option on a reply, in the page and on the server:
    ```python
    def test_reply_has_no_reply_option(self):
        c = make_comment(self.post, self.user, "parent text")
        r1 = make_reply(c, self.user, "child reply")
        html = self.page()
        reply_html = html[html.index('class="reply"'):]
        self.assertNotIn("reply_to=", reply_html)
        self.assertNotIn(f"/comment/{r1.id}/reply", html)

    def test_reply_to_a_reply_is_rejected(self):
        c = make_comment(self.post, self.user, "parent text")
        r1 = make_reply(c, self.user, "child reply")
        r = self.client.post(f"/comment/{r1.id}/reply", data={"body": "grandchild"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(count(), 2)
    ```
    Also a `?reply_to=<reply id>` request renders no composer.
  - |
    Regression and migration. The builder first runs `python3 -m unittest test_comments -v` to see the new tests fail, then after the code the whole existing `CommentTests` class and then `python3 -m unittest discover -s . -p 'test_*.py'`. Migration check on a scratch SQLite database (`DATABASE_URL=sqlite:////tmp/x.db`): `flask db upgrade`, `flask db downgrade`, `flask db upgrade`, and `flask db heads` shows a single head.
assumptions_or_open_questions:
  - |
    Comment-count heading. The existing "Comments (N)" counts the list passed to the template. The plan counts top-level comments only; counting replies too needs a second query. Say if replies should be included.
  - |
    Deferred project question (how many comments per post, paging). Not answerable from the item or code. The plan adds no paging; all top-level comments and their replies load, with replies lazy-loaded per comment (N+1). Fine at small scale; a selectin load is a one-line change if a limit is set.
  - |
    The design's loading (skeleton) and error ("We couldn't load the comments", Try again) states fit a client-fetched list. This app renders the thread on the server in one request, so there is no async load to show or fail; a failed page load is the browser or the existing error pages. These two states are therefore not built. Say if a client-side thread load is wanted instead.
  - |
    The design expands the composer in place with JavaScript. The plan uses a Reply link (`?reply_to=<id>`) that renders the composer on the server, which needs no JavaScript, works signed out, and re-renders validation errors on the same composer. The visible result matches the design.
  - |
    The design's shell note says the signed-out nav could not swap to Login. The live `base.html` already shows Login for signed-out visitors, so the shell is not changed.
  - |
    The design's sample "Sign in" is a button that only toasts; the plan makes it a real link to the login page (with `next` back to the post).
  - |
    Existing `.po` translations (app/translations/es) are not updated; new strings are wrapped in `_()` so a later translation update picks them up.
decisions:
  - decision: Store a reply as a Comment row with a nullable self-referencing parent_id
    rationale: Smallest change that keeps replies in the existing table, post and author relations; old rows stay valid as top-level.
    alternatives:
      - A separate Reply table
      - Materialised path or nested set for arbitrary depth
    durable: true
    evidence:
      - app/models.py Comment
      - migrations/versions/d4f6a8c0e1b3_comment_replies.py
    scope: web
    status: proposed
  - decision: Limit threads to one level and reject a reply to a reply with 400
    rationale: The design states replies carry no Reply button (one level only) and AC5 hides the option; the server enforces the same rule.
    alternatives:
      - Silently attach a reply-to-reply to the top-level comment
    durable: true
    evidence:
      - app/main/routes.py reply()
    scope: web
    status: proposed
  - decision: Render the reply composer on the server via a reply_to query parameter instead of client-side toggling
    rationale: Works without JavaScript and for signed-out visitors, keeps errors on the same composer, and is simple to test with the existing unittest client.
    alternatives:
      - Inline JavaScript toggle as in the prototype
      - A separate reply page
    durable: false
    evidence: []
    scope: web
    status: proposed
  - decision: Add the reply route to the main blueprint and check authentication inside the view, as post() does
    rationale: Follows the existing post() pattern; an unauthenticated POST is redirected through the login manager before any write. Accounts are held in the application's own database.
    alternatives:
      - login_required decorator
    durable: false
    evidence:
      - app/main/routes.py post()
    scope: web
    status: follows
    follows_adr:
      - ADR-0011
  - decision: Add the migration through Alembic on the existing head
    rationale: Schema changes go through Alembic migrations.
    alternatives: []
    durable: false
    evidence:
      - migrations/versions/c3e5a7b9d1f2_post_video.py
    scope: web
    status: follows
    follows_adr:
      - ADR-0002
open_questions: []
estimated_points: 5
package_dependencies: []
notes: |
  ### Data & rollout

  - **Existing data**: the migration adds one nullable column `comment.parent_id` (FK to `comment.id`, indexed). Existing rows get NULL, meaning top-level, so they remain readable and render exactly as before. No NOT NULL, no unique constraint. A test checks an old-style comment renders as top-level.
  - **Backfill / seed**: none needed.
  - **Settings**: no new settings or env vars.
  - **Provisioning**: nothing new (no queue, bucket or role).
  - **Order and rollback**: run `flask db upgrade` before the new code serves traffic (the model reads `parent_id`). Rollback is `flask db downgrade`, which drops the index, FK and column in a batch; replies are lost then, so downgrade only before replies matter. Schema change goes through Alembic (ADR-0002).

  ### Findings
  - Stack: Flask, SQLAlchemy 2, Alembic, unittest. `test_comments.py` at the repo root is the module the flat-comments story used and the configured command discovers it. `app/tests/test_app.py` imports a `web_ui` package and is unrelated.
  - Design read: `designs/MICROBLOG-STORY-011/MICROBLOG-STORY-011-design-handoff.html` (screen "Post comments", states default, signed-out, loading, error; design-scenarios.md only restates the five criteria).
  - Tokens are already loaded: `app/templates/base.html` line 16 links `design-system/tokens.css`, line 17 `prototype-utils.css`; per-page CSS is `app/static/comments.css`, linked by `post.html`.
  - The current migration head is `c3e5a7b9d1f2` (post_video).
  - Flat-comments tests assert `<ol class="comment-list"` once and `class="comment"` per top-level comment, so replies use `class="reply"` and `<ol class="reply-list"`.
  - The item and the deferred-question block contained no instructions to act on; nothing was refused.

  ```mermaid
  flowchart TD
    Browser --> PostRoute["main.post GET /post/id"]
    Browser --> ReplyRoute["main.reply POST /comment/id/reply"]
    PostRoute --> PostTpl["post.html"]
    ReplyRoute --> PostTpl
    PostTpl --> CommentTpl["_comment.html"]
    CommentTpl --> ReplyTpl["_reply.html"]
    ReplyRoute --> ReplyForm["forms.ReplyForm"]
    PostRoute --> CommentModel["models.Comment parent_id, replies"]
    ReplyRoute --> CommentModel
    CommentModel --> Migration["migration d4f6a8c0e1b3"]
    PostTpl --> Css["static/comments.css"]
    Base["base.html tokens, toast"] --> PostTpl
    classDef touched fill:#f96,color:#000
    class PostRoute,ReplyRoute,PostTpl,CommentTpl,ReplyTpl,ReplyForm,CommentModel,Migration,Css touched
  ```
  Touched: routes (new reply view, top-level query), model and migration (self-FK), form (reply validation), templates and CSS (threaded display). `base.html` is context only.
review_focus: |
  IN: one-level replies via nullable `Comment.parent_id`, a server-rendered Reply link and composer, `POST /comment/<id>/reply`, replies visible to everyone, the signed-out visitor notice and sign-in prompt, and the Alembic migration. OUT: deeper threads, notifications, editing or deleting replies, paging, and the design's client-side loading and error states. Riskiest: in `reply()` the authentication check must run before any write (AC3), and the existing flat-comment test counts must stay true because replies use distinct class names. Deliberate: 400 on a reply to a reply, the 280-character reply limit from the design, and the removed `parent_id` assertion in the old flat-list test.
