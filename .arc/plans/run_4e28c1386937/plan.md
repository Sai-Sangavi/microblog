summary: |
  Add the upload-failed state to the New post page. Today `app/templates/new_post.html` handles a failed upload (network error via `xhr.onerror`, or a non-200 response) by silently resetting to the Choose video dropzone and showing a one-line `#video-error`. This story replaces that with the approved design's failed state: a danger alert above the form, the member's text untouched, a failed video card with Try again, and a Remove video / Publish without video action row. Network and file errors differ only in the alert message. The server needs no change: a failed upload never yields a token, so Publish without video is an ordinary text-only POST to `/new_post` that already redirects to Home and puts the post first in the feed.
scope:
  - description: |
      Failed-state markup in `new_post.html`, taken from the design's `error` / `error-file` states (STORY-015 prototype):
      - `<div class="alert alert-danger" role="alert" id="upload-error" hidden>` as the first child of the form (above the text field). Message text is set by JS.
      - Inside `#video-card`, a `<div class="card failed-card stack-sm" id="video-failed" hidden>` holding a `.file-row` (`.thumb` with the alert icon, `.file-name`, `<span class="text-danger text-bold">Upload failed</span>`) and a `<button type="button" class="btn btn-secondary" id="retry-upload">Try again</button>`.
      - In `.form-actions`, add `<button type="button" class="btn btn-secondary" id="remove-video" hidden>Remove video</button>` and `<button type="submit" class="btn btn-primary" id="publish-without-video" hidden>Publish without video</button>`. While failed, the Cancel link and the normal Publish button are hidden so there is one `.btn-primary` per view (UI guidelines).
      - All strings via `_()`; voice per guidelines (sentence case, says what to do next, never blames the user).
    files:
      - app/templates/new_post.html
    rationale: |
      Design elements read: `.alert.alert-danger[role=alert]` above the textarea; `.card.failed-card` with `.file-row`/`.thumb`/"Upload failed"; Try again inside the card; Remove video (secondary) and Publish without video (primary) in `.form-actions`. Classes `alert-danger`, `card`, `btn-*`, `text-danger`, `text-bold`, `stack-sm`, `file-row`, `thumb` are already defined in `app/static/design-system/prototype-utils.css` or `app/static/new_post.css`, both loaded (base.html lines 16-17, new_post.html styles block).
  - description: |
      Failed-state behaviour in the page script of `new_post.html`:
      ```js
      let lastFile = null;                       // kept so Try again re-sends the same file
      function showFailed(kind, file) { /* kind: 'network' | 'file' */ }
      function hideFailed() { /* hide #upload-error, #video-failed, #remove-video, #publish-without-video */ }
      ```
      - `startUpload(file)` sets `lastFile = file`, calls `hideFailed()`, and after the oversize pre-check proceeds as today (that pre-check is not an upload in progress and keeps its current inline message).
      - `xhr.onerror` -> `showFailed('network')`. `xhr.onload` non-200 or no token (including 400 and 413) -> `showFailed('file')`. Neither calls `showDefault()` any more. `showFailed` sets `uploading=false`, clears `tokenInput`, hides the progress row and dropzone, shows the failed card, alert (network message: "Your video didn't upload because the connection dropped. Your text is safe. Try again, or post without the video."; file message: "We couldn't read NAME. Try again, or remove it and choose a different MP4 or MOV file. Your text is safe." with NAME inserted via a `%(name)s`-style translated template), sets the alert `aria-describedby` target, and moves focus to the alert.
      - Try again -> `hideFailed(); startUpload(lastFile)` (shows the in-progress card again).
      - Remove video -> `hideFailed(); lastFile = null; showDefault()` so no video is attached (token empty, file input cleared) and the dropzone with Choose video returns; the text is untouched.
      - Publish without video is a submit button: its handler sets `tokenInput.value = ''` before the native submit. `sync()` disables it when `box.value.trim()` is empty (design assumption 3) and also hides the normal Publish and Cancel while failed.
      - The script never writes `box.value`, so the text survives every transition.
    files:
      - app/templates/new_post.html
    rationale: |
      Current handlers at the `xhr.onload` else-branch and `xhr.onerror` call `showDefault()`, which discards the failure. `cancelUpload` and the success path are left as they are.
  - description: |
      Add the design's two `.failed-card` rules, using tokens only:
      ```css
      .failed-card { border-color: var(--color-danger); background: var(--color-danger-bg); }
      .failed-card .thumb { color: var(--color-danger); border-color: var(--color-danger); background: var(--color-bg); }
      ```
    files:
      - app/static/new_post.css
    rationale: |
      `.failed-card` is defined only in the prototype's inline style (design line 1015-1016), not in any loaded stylesheet, so it is defined in the app on the same tokens (`--color-danger`, `--color-danger-bg`, `--color-bg`).
  - description: |
      Tests in `test_video_upload.py` (new class or additions to `VideoUploadTests`). The JS cannot run under unittest (as the existing comment above `test_page_ships_progress_and_cancel_hooks` already says), so the failed state is covered by asserting the rendered DOM hooks plus the server contract of Publish without video; the browser behaviour is checked manually (see notes).
    files:
      - test_video_upload.py
    rationale: |
      Follows the existing pattern in the file (DOM-hook assertions plus server round trips).
tests:
  - |
    AC1/AC2 (failed-state hooks ship on the page). Write first, it fails until the markup exists:
    ```python
    def test_page_ships_upload_failed_state_hooks(self):
        html = self.client.get("/new_post").get_data(as_text=True)
        self.assertRegex(html, r'<div[^>]*class="alert alert-danger"[^>]*id="upload-error"[^>]*role="alert"|<div[^>]*role="alert"[^>]*id="upload-error"')
        self.assertIn("Upload failed", html)
        self.assertRegex(html, r'<button[^>]*id="retry-upload"')
        self.assertIn("connection dropped", html)       # network message
        self.assertIn("We couldn", html)                 # file message
    ```
  - |
    AC3 (text kept): the failed state only shows/hides elements around the textarea and the script never assigns to it. Assert the textarea is outside the toggled blocks and a re-display keeps text:
    ```python
    def test_text_field_is_not_inside_failed_state_blocks(self):
        html = self.client.post("/new_post", data={"body": "x" * 141}).get_data(as_text=True)
        self.assertIn("x" * 141, html)
        self.assertNotIn("box.value =", html)
    ```
  - |
    AC4 (Try again) and AC5/AC6 (Remove video): the buttons exist and are hidden by default, and the dropzone with Choose video is still rendered for Remove video to restore:
    ```python
    def test_failed_state_actions_present_and_hidden_by_default(self):
        html = self.client.get("/new_post").get_data(as_text=True)
        self.assertRegex(html, r'<button[^>]*id="remove-video"[^>]*\bhidden\b')
        self.assertRegex(html, r'<button[^>]*id="publish-without-video"[^>]*\bhidden\b')
        self.assertIn("Remove video", html)
        self.assertRegex(html, r'<button[^>]*id="choose-video"')
    ```
  - |
    AC5 (no video attached after Remove video): a failed upload leaves nothing pending, and publishing afterwards stores no video:
    ```python
    def test_failed_upload_leaves_no_video_attached(self):
        r = self.upload("notes.txt")            # file error: rejected by the server
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.pending_files(), [])
        self.client.post("/new_post", data={"body": "hi", "video_token": ""})
        self.assertIsNone(db.session.scalar(sa.select(Post)).video_filename)
    ```
  - |
    AC7 (Publish without video goes to Home), text non-empty and token empty because the upload failed:
    ```python
    def test_publish_without_video_redirects_home(self):
        r = self.client.post("/new_post", data={"body": "Our weekend hike.", "video_token": ""})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/index") or r.headers["Location"] == "/")
    ```
  - |
    AC8 (text-only post is at the top of Home), including when an older post exists:
    ```python
    def test_text_only_post_after_failed_upload_is_first_on_home(self):
        db.session.add(Post(body="older", author=self.user)); db.session.commit()
        self.client.post("/new_post", data={"body": "Our weekend hike.", "video_token": ""})
        html = self.client.get("/index").get_data(as_text=True)
        self.assertLess(html.index("Our weekend hike."), html.index("older"))
        self.assertNotIn("<video", html)
    ```
  - |
    Also assert Publish without video is disabled when the text is empty is client-side only (`sync()`), so it is covered in the manual browser check, not unittest. Narrow command: `python3 -m unittest test_video_upload -v`.
assumptions_or_open_questions:
  - |
    Retention and cleanup of uploaded videos (the project-wide planning question from MICROBLOG-EPIC-002) is not settled by any ADR I read. For this story, a failed upload never produces a token, so there is nothing abandoned to clean up. The existing `_purge_pending` in `app/main/videos.py` already removes a user's earlier pending file and any pending file older than 24 hours. I am not changing retention here; a person should answer the epic-level question before a later story relies on it.
  - |
    How a failure is detected: `xhr.onerror` is treated as the network error and any non-200 or token-less response (400 wrong type, 413 too large, a 5xx) as the file error. The 5xx case is a judgement call because the story names only network and file errors. The design uses the same two messages.
  - |
    The Playwright-style behaviour (a real failure, Try again resuming, focus) cannot be run under the project's unittest command. I am assuming a manual browser check is acceptable for the JS paths, as the existing video tests already do.
  - |
    Try again for a file error re-sends the same file (design assumption 1). If the server rejected it for type, retrying will fail the same way, and the member should use Remove video.
decisions:
  - decision: Keep the failed state client-side with no new route or model change
    rationale: A failed upload never receives a token, so Publish without video is the existing text-only POST to /new_post, which already redirects to Home with the post first in the feed.
    alternatives:
      - Add a server endpoint that records failed uploads
      - Re-render the page from the server with a failed-upload flag
    durable: false
    scope: web
    status: proposed
    evidence: []
  - decision: Hide the normal Publish and Cancel controls while the upload has failed
    rationale: The design's failed state shows only Remove video and Publish without video in the action row, which keeps one btn-primary per view per the UI guidelines.
    alternatives:
      - Keep Publish visible but disabled next to Publish without video
    durable: false
    scope: web
    status: proposed
    evidence: []
  - decision: Keep the File object in memory so Try again re-sends it without another file picker
    rationale: Matches the design (Try again returns straight to the in-progress card); a page reload loses the file, which is acceptable because the text is kept in the field only until reload anyway.
    alternatives:
      - Reopen the file picker on Try again
    durable: false
    scope: web
    status: proposed
    evidence: []
open_questions: []
estimated_points: 3
package_dependencies: []
notes: |
  ### Data & rollout
  None — template, CSS and test changes only; no schema, stored data, settings or provisioning. Safe to roll back by reverting the commit.

  ### Design and token loading
  The prototype (`MICROBLOG-STORY-015-design.html`, screens New post `error` and `error-file`, Home `default posted`) was read in full for these states. Tokens are already loaded by `app/templates/base.html` line 16 (`design-system/tokens.css`) and line 17 (`design-system/prototype-utils.css`); page styles come from `app/static/new_post.css`. Tokens used: `--color-danger`, `--color-danger-bg`, `--color-bg`. No new colour or pixel literals. The design's Home "posted" toast already exists via `flash(_("Posted"), "toast")` in `new_post()`.

  Design versus ACs: no conflict. Design notes that "Cancel upload" keeps STORY-014's behaviour (returns to default), which this plan leaves untouched.

  ### Manual check (JS paths)
  In a browser, with devtools set to Offline during an upload, and again with a `.txt` renamed to `.mp4` is not needed (the server rejects by extension, so use a `.txt`): confirm the alert, text kept, Try again shows progress, Remove video shows Choose video, and Publish without video lands on Home with the post first.

  ```mermaid
  flowchart TD
    T[new_post.html - failed state markup and script] -->|POST /new_post/video| U[routes.upload_video]
    T -->|POST /new_post, empty video_token| N[routes.new_post]
    N -->|redirect| I[routes.index feed]
    U --> V[videos.save_pending]
    C[new_post.css - failed-card] --> T
    X[test_video_upload.py] --> N
    classDef touched fill:#f96,color:#000
    class T,C,X touched
  ```
review_focus: |
  IN scope: the upload-failed state only (network/file error, Try again, Remove video, Publish without video) in `new_post.html`, `new_post.css` and `test_video_upload.py`. OUT: server routes, models, retention policy for videos, and the 014 happy path and Cancel upload. Riskiest part is the page script: failure must no longer call `showDefault()`, must never touch the textarea, and Publish without video must clear `video_token` before submit. The unittest suite can only assert DOM hooks and the server contract, so the JS behaviour relies on the manual browser check in notes.
