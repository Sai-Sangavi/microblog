summary: |
  Let a comment's author and the owner of its post delete a comment from the post page (`/post/<id>`). Server side: a new `POST /comment/<id>/delete` route in `app/main/routes.py` that is login-required, CSRF-protected (via `EmptyForm`), and refuses (403) anyone who is neither the comment author nor the post owner, and any comment that has replies. Template side: `_comment.html` shows a `.btn.btn-danger.btn-sm` Delete button (same markup as the existing environment delete in `projects/environments.html`) only when the viewer may delete; it opens a `.modal` confirmation ("Delete this comment?" with Cancel and "Delete comment") built from the approved prototype. Confirming posts the form, deletes the row, and flashes a "Comment deleted" toast; Cancel just closes the modal. No edit action is added anywhere. Replies do not exist in the data model yet (comments are one flat list, and `test_comments.py` asserts there is no `parent_id` column), so "has replies" is a `Comment.has_replies` property that is always False today and is the single place the threaded-replies story will change.

scope:
  - description: |
      Add `Comment.has_replies` and a permission helper on the model.

      ```python
      class Comment(db.Model):
          @property
          def has_replies(self) -> bool:
              # Flat comments only: replies arrive with the threaded-replies story.
              return False

          def can_be_deleted_by(self, user) -> bool:
              return (
                  user.is_authenticated
                  and not self.has_replies
                  and user.id in (self.user_id, self.post.user_id)
              )
      ```
    files:
      - app/models.py
    rationale: |
      One rule shared by the template (show/hide button) and the route (enforce), so a hidden button is never the only protection (AC 1, 2, 6, 9). No schema change: no migration, no `parent_id` column. Purely additive: `Comment` gains a property and a method, and `User` and `Post` are not touched. The other importers of `app.models` (app/api/auth.py, app/api/users.py, app/auth/forms.py, app/auth/routes.py, app/main/forms.py, app/tasks.py, microblog.py, tests.py, app/email.py, app/projects/forms.py) use `User`, `Post`, `Message` or `Environment` only, so their behaviour is unchanged. The new names are not columns, so the Alembic migrations are unaffected.
  - description: |
      Add the delete route.

      ```python
      @bp.route("/comment/<int:id>/delete", methods=["POST"])
      @login_required
      def delete_comment(id):
          comment = db.get_or_404(Comment, id)
          if not comment.can_be_deleted_by(current_user):
              abort(403)
          form = EmptyForm()
          if not form.validate_on_submit():
              abort(400)
          post_id = comment.post_id
          db.session.delete(comment)
          db.session.commit()
          flash(_("Comment deleted"), "toast")
          return redirect(url_for("main.post", id=post_id) + "#comments")
      ```

      Flash category `toast` is already rendered by `base.html` as a self-dismissing `.toast`.
    files:
      - app/main/routes.py
    rationale: |
      Server-side authorisation and CSRF (EmptyForm, same as `delete_environment` in `app/projects/routes.py`). The redirect-after-POST mirrors the existing comment-create flow in `post()`. Unknown comment gives 404 via `db.get_or_404`; anonymous POST is redirected to login by `@login_required`. Additive only: the new `delete_comment` view adds a route to the existing `main` blueprint and leaves `index`, `post` and the other views as they are. The only edit to `post()` is one extra `delete_form=EmptyForm()` template argument. Other files that share names with it (`index` in app/auth/routes.py, app/search.py and app/src/web_ui/__init__.py; `post` in app/main/forms.py, app/tasks.py, app/translate.py and the migrations 2b017edaa91f_add_language_to_posts.py, 780739b227a7_posts_table.py, b2d4f6a8c0e1_comments.py and c3e5a7b9d1f2_post_video.py; `messages` in app/cli.py and d049de007ccf_private_messages.py; `notifications` in f7ac3d27bb1d_notifications.py) refer to unrelated local names or table names, so they are not affected.
  - description: |
      Render the delete action and confirm modal per deletable comment in `_comment.html`, and pass an `EmptyForm` as `delete_form` from the `post()` view.

      Per prototype `MICROBLOG-STORY-012-design-handoff.html`: comment header (`.avatar-sm` + username + time) and body stay as today; when `comment.can_be_deleted_by(current_user)`, add a `.cluster` footer holding `<button type="button" class="btn btn-danger btn-sm" data-open-modal="confirm-delete-{{ comment.id }}" aria-label="{{ _('Delete comment by %(user)s', user=comment.author.username) }}">{{ _('Delete') }}</button>` (the prototype also shows a trash icon; the app has no icon sprite loaded, so the icon is omitted, see open questions). The modal copies the prototype: `.backdrop` + `.modal` with `role="alertdialog" aria-modal="true"`, `aria-labelledby`/`aria-describedby`, heading `_('Delete this comment?')`, text `_('This removes the comment from the post for everyone. You can\'t undo it.')`, a quote of the comment body, and a `.cluster` (right-aligned) with a `.btn.btn-secondary` `_('Cancel')` button and a `<form method="post" action="{{ url_for('main.delete_comment', id=comment.id) }}">` containing `delete_form.hidden_tag()` and `.btn.btn-danger` `_('Delete comment')`. No edit control is rendered (AC 8). The prototype's "N replies" `.badge-neutral` is not rendered because replies do not exist yet.

      `post()` change: `return render_template("post.html", ..., delete_form=EmptyForm())`.
    files:
      - app/templates/_comment.html
      - app/main/routes.py
    rationale: |
      AC 1, 2, 3, 6, 7, 8, 9. Danger style matches the only existing delete (`btn btn-danger btn-sm` in `app/templates/projects/environments.html`), defined in `design-system/prototype-utils.css` (`.btn-danger`, `.btn-sm`, `.modal`, `.backdrop`, `.cluster`), which `base.html` line 17 already loads together with `tokens.css` (line 16). One modal per deletable comment keeps the form action static and needs no JS to build URLs. Every string is wrapped in `_()`.
  - description: |
      Tiny inline script in `post.html` (next to the existing counter script) that toggles `.is-open` on the matching `.modal` and `.backdrop`: buttons with `data-open-modal` open it and move focus to Cancel; `[data-close-modal]` buttons, a backdrop click and Escape close it and return focus to the trigger. Add a small `.comment-actions` rule (flex, gap var(--space-2), margin-top var(--space-2)) to `comments.css`, and a quote style for the modal using only tokens (`--color-bg-subtle`, `--radius-md`, `--space-2`, `--space-3`).
    files:
      - app/templates/post.html
      - app/static/comments.css
    rationale: |
      AC 3 and 5: the confirm opens, and Cancel closes it leaving the comment. The prototype's modal behaviour (open, cancel, confirm) uses `.is-open`, which is what `prototype-utils.css` lines 187-195 define. Only token values are used; no colour or pixel literals.
  - description: |
      Add tests (written first) to the existing comment test module, see `tests`.
    files:
      - test_comments.py
    rationale: |
      Follows the existing `unittest` layout there (`TestConfig`, `make_user`, `make_comment`, `count`). The project test command picks it up via `test_*.py` discovery. Existing helpers (`count`, `make_user`, `make_comment`) keep their signatures; `app/tasks.py` has its own unrelated `count` name and does not import from the test module.
  - description: |
      Add Spanish translations for the new strings.
    files:
      - app/translations/es/LC_MESSAGES/messages.po
    rationale: |
      The app is localised (`app/translations/es`) and the UI guidelines require every visible string to be translatable. Strings are wrapped in `_()` regardless; `.po` entries are the best-effort follow-up.

tests:
  - |
    AC 1 — author sees delete. In `test_comments.py`, class `CommentDeleteTests` (same setUp as `CommentTests`, plus `self.other = make_user("bobby")`):
    ```python
    def test_author_sees_delete_on_own_comment(self):
        c = make_comment(self.post, self.other, "bobby text")
        self.client.get("/auth/logout")
        self.client.post("/auth/login", data={"username": "bobby", "password": "cat"})
        html = self.page()
        self.assertIn(f'action="/comment/{c.id}/delete"', html)
    ```
  - |
    AC 2 — post owner sees delete on another user's comment:
    ```python
    def test_post_owner_sees_delete_on_others_comment(self):
        c = make_comment(self.post, self.other, "bobby text")   # logged in as susan, who owns the post
        self.assertIn(f'action="/comment/{c.id}/delete"', self.page())
    ```
  - |
    AC 3 — activating delete shows a confirmation. The modal markup is rendered closed and the trigger points at it:
    ```python
    def test_delete_opens_confirmation(self):
        c = make_comment(self.post, self.other, "bobby text")
        html = self.page()
        self.assertIn(f'data-open-modal="confirm-delete-{c.id}"', html)
        self.assertIn('role="alertdialog"', html)
        self.assertIn("Delete this comment?", html)
    ```
  - |
    AC 4 — confirming deletes the comment (route test, and the comment is gone from the list):
    ```python
    def test_confirm_deletes_comment(self):
        c = make_comment(self.post, self.other, "bobby text")
        r = self.client.post(f"/comment/{c.id}/delete", follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(count(), 0)
        html = r.get_data(as_text=True)
        self.assertNotIn("bobby text", html)
        self.assertIn("Comment deleted", html)
    ```
    plus: comment author (not post owner) can delete their own comment via POST, and a second comment on the post is untouched.
  - |
    AC 5 — cancelling leaves the comment. Cancel is client-side only, so the test asserts the Cancel control is not a submit and no request is needed:
    ```python
    def test_cancel_is_not_a_submit_and_comment_stays(self):
        c = make_comment(self.post, self.other, "bobby text")
        html = self.page()
        self.assertRegex(html, r'<button type="button"[^>]*data-close-modal[^>]*>\s*Cancel')
        self.assertEqual(count(), 1)
        self.assertIn("bobby text", self.page())
    ```
  - |
    AC 6 — a third user sees no delete action and cannot delete by POST:
    ```python
    def test_unrelated_user_has_no_delete(self):
        c = make_comment(self.post, self.other, "bobby text")
        make_user("carol")
        carol = self.app.test_client()
        carol.post("/auth/login", data={"username": "carol", "password": "cat"})
        html = carol.get(self.url).get_data(as_text=True)
        self.assertNotIn(f"/comment/{c.id}/delete", html)
        self.assertEqual(carol.post(f"/comment/{c.id}/delete").status_code, 403)
        self.assertEqual(count(), 1)
    ```
    Also: a signed-out visitor sees no delete action, and an anonymous POST returns 302 to `/auth/login` with the comment kept.
  - |
    AC 7 — the delete action is the same danger button as deleting an environment:
    ```python
    def test_delete_button_is_danger_small(self):
        make_comment(self.post, self.other, "bobby text")
        self.assertRegex(self.page(), r'<button[^>]*class="btn btn-danger btn-sm"[^>]*>\s*Delete')
    ```
  - |
    AC 8 — no edit action, for the author and the owner:
    ```python
    def test_no_edit_action(self):
        make_comment(self.post, self.user, "my own")
        html = self.page().lower()
        self.assertNotIn("edit comment", html)
        self.assertNotIn("/comment/1/edit", html)
        self.assertNotIn(">edit<", html)
    ```
  - |
    AC 9 — a comment with replies has no delete action and the route refuses it. Replies are not modelled, so patch the property:
    ```python
    from unittest.mock import patch, PropertyMock

    def test_comment_with_replies_has_no_delete(self):
        c = make_comment(self.post, self.user, "has kids")
        with patch.object(Comment, "has_replies", new_callable=PropertyMock, return_value=True):
            self.assertNotIn(f"/comment/{c.id}/delete", self.page())
            self.assertEqual(self.client.post(f"/comment/{c.id}/delete").status_code, 403)
        self.assertEqual(count(), 1)
    ```
  - |
    Guard rails: `POST /comment/999/delete` returns 404; `GET /comment/<id>/delete` returns 405; the existing `test_comments_are_one_flat_list` still passes (`parent_id` is not added). Narrow run command: `python3 -m unittest test_comments -v` (full suite: `python3 -m unittest discover -s . -p 'test_*.py'`).

assumptions_or_open_questions:
  - |
    The deferred project-wide question "how many comments per post, does the list need paging?" is not answered by this story or the code: `post()` loads every comment unpaged and nothing here changes that. Deleting does not depend on it. Left for the person who owns the comments list.
  - |
    Replies do not exist in the model (`Comment` has no `parent_id`; `test_comments.py` asserts that). So AC 9 can only be verified by patching `Comment.has_replies`; the real definition of "has replies" is for the threaded-replies story to supply.
  - |
    The prototype's Delete button carries a trash icon from an SVG sprite and the "N replies" badge. The production base template loads no icon sprite, so the plan renders a text-only Delete button and no reply badge (replies do not exist). Say so if an icon should be added.
  - |
    The prototype shows an in-modal error state ("delete failed") and loading skeletons. With a server-rendered redirect flow, a failed delete (CSRF failure or database error) is shown as a flash `.alert` on the reloaded page rather than inside the open modal; the existing post page already has an empty state and renders server-side, so no skeleton is added. Treated as acceptable.
  - |
    "Like deleting a post": the app has no post-delete feature; the only existing destructive control is the environment delete (`btn btn-danger btn-sm`). The plan matches that markup and the UI guidelines (`.btn-danger` plus `.modal`), and adds the modal because the guidelines require one.

decisions:
  - decision: Enforce delete permission on the server with one model method used by both the route and the template.
    rationale: A hidden button is not authorisation; a shared `can_be_deleted_by` keeps the button and the 403 consistent, and gives the threaded-replies story one place to change.
    alternatives:
      - Check ownership only in the template
      - Duplicate the check inline in the route
    durable: true
    evidence:
      - app/models.py Comment.can_be_deleted_by
    scope: web
    status: proposed
  - decision: Delete with a CSRF-protected POST form and redirect back to the post with a toast flash.
    rationale: Matches the existing `delete_environment` and comment-create patterns and the server-rendered app; no new JSON API or fetch code.
    alternatives:
      - HTTP DELETE via fetch with in-place DOM removal
    durable: false
    evidence: []
    scope: web
    status: follows
    follows_adr:
      - ADR-0001
  - decision: Render one confirm modal per deletable comment and toggle it with a small inline script.
    rationale: The form action stays static, and no JS has to build URLs; the design system provides `.modal`/`.backdrop` with `.is-open` but no script.
    alternatives:
      - A single shared modal whose form action is set by JS
      - Bootstrap's modal (already loaded) instead of the design-system `.modal`
    durable: false
    evidence: []
    scope: web
    status: proposed
  - decision: Treat every comment as having no replies today via `Comment.has_replies` returning False.
    rationale: There is no reply data; a property gives AC 9 a seam without a schema change or migration.
    alternatives:
      - Add a nullable parent_id column now (breaks the existing flat-list test and is out of scope)
    durable: true
    evidence:
      - test_comments.py test_comments_are_one_flat_list
    scope: web
    status: proposed

open_questions: []

estimated_points: 3

package_dependencies: []

notes: |
  ### Data & rollout
  None — no schema change, no migration, no new setting. Deleting removes one `comment` row; existing comments are unchanged and stay readable. No backfill, seed or provisioning. Rollback is reverting the code (the route and template are additive; deleted rows are not recoverable, which the confirm text states).

  UI wiring (verified by reading the files): `app/templates/base.html` line 16 loads `design-system/tokens.css` and line 17 `design-system/prototype-utils.css`, which define `.btn-danger`, `.btn-sm`, `.btn-secondary`, `.cluster`, `.stack`, `.modal`, `.backdrop`, `.toast`. `post.html` already loads `comments.css`. The `toast` flash category is already rendered by `base.html`. Tokens used in the new CSS: `--space-2`, `--space-3`, `--color-bg-subtle`, `--radius-md`. Prototype `.page`/`.c-actions` rules are mapped onto the existing `.post-page` and a new `.comment-actions`. The prototype's `data-component="card"` comment cards differ from production's `<li class="comment">` rows with borders; the existing production list style is kept, since changing it is not in any acceptance criterion (flagged for the reviewer).

  ```mermaid
  flowchart TD
    post_html[post.html: modal script] --> comment_html[_comment.html: Delete button + modal]
    comment_html -->|POST /comment/id/delete| route[main/routes.py: delete_comment]
    route --> model[models.py: Comment.can_be_deleted_by / has_replies]
    comment_html --> model
    post_view[main/routes.py: post view] --> post_html
    test[test_comments.py] --> route
    classDef touched fill:#f96,color:#000
    class post_html,comment_html,route,model,post_view,test touched
  ```

review_focus: |
  IN scope: delete only (author or post owner, comments without replies), danger button plus modal confirm, server-side 403 enforcement, no edit action. OUT: replies/threads, editing, paging, new icons. Riskiest part: authorisation (route must enforce the same rule as the template, including CSRF and the has_replies refusal) and the inline modal script (focus/Escape). `has_replies` is deliberately a constant False because the data model has no replies yet; AC 9 is tested by patching it.
