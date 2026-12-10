# Microblog UI guidelines

These rules apply to every screen of Microblog. Classes come from `prototype-utils.css`; values come from the project's `tokens.css`, referred to here by token name.

## Navigation

- **One top navigation, in this order:** Home, Explore, a search field, then New post, Messages, Profile, Logout — because that is the order the live app's top bar already uses, and members know it.
- **Section keys:** `home`, `explore`, `new-post`, `messages`, `profile`, `logout` (`data-nav-key`) — so a screen can mark its section as the current page with `aria-current="page"`.
- **Profile is the account destination.** There is no separate account, saved or cart area — the product has none, so don't add one.
- **Signed-out visitors see Login in place of the member items** (New post, Messages, Profile, Logout) — those need a member, and the rest of the bar stays the same.
- **Messages carries an unread count as a `.badge-danger`**, hidden at zero — the live app shows the count in the nav so members notice new messages without opening the inbox.
- **On small screens the navigation collapses behind a menu button**, not a second bar — the top bar is the only navigation, so it must fit a phone.
- **Header, navigation and footer belong to the shell** — screens only fill the content area and never draw their own top bar.

## Layout and density

- **One centred column of at most `--size-container`** (`.container`) — the product is a reading feed, and a single column keeps posts easy to scan.
- **Stack screen sections with `.stack`; put actions side by side with `.cluster`** — both space on the `--space-*` tokens, so rhythm is the same everywhere.
- **Each post, comment and message summary is a `.card`** — it is the one repeating unit of the feed, so it should look the same wherever it appears.
- **Use `.grid` only for collections of equal items** (for example people in search results); the feed itself stays a single column — posts have different lengths and read in order.
- **Keep density comfortable:** controls keep the default `--size-control` height, and `.btn-sm` is for actions repeated inside a post (reply, delete) — the app is used on phones, where small targets cause mis-taps.

## Components for each job

- **Page-level action:** one `.btn-primary` per screen (Post, Send, Sign in); everything else is `.btn-secondary` or `.btn-ghost` — a single obvious next step suits a posting-focused app.
- **Destructive action** (delete a post or comment) uses `.btn-danger` and a `.modal` confirmation — deletes can't be undone.
- **Forms:** wrap every control in `.field` with a visible label; show the problem in `.field-error` and mark the control `.is-invalid` — the app's forms (login, register, edit profile, new post) are short and label-led.
- **Writing a post or comment uses `.textarea`**, with `.field-hint` for any limit (such as the video size) — posts are the core action and limits must be seen before they are hit.
- **Confirmations of a finished action ("Your post is live") use `.toast`** that dismisses itself — the live app already shows a short toast after posting and it must not block the next step.
- **Messages the member must read** (validation summary, failed upload, background task progress) use `.alert` — they stay on screen until the member acts; use `.alert-success` for task progress and `.alert-info` for plain notices, as the live app does.
- **Switching between views of the same list** uses `.tabs`; a choice among a few options uses `.dropdown` — they change the view without leaving the page.
- **People are shown with `.avatar` and their username**, in `.avatar-sm` inside post and comment headers — it ties each post to its author at a glance.
- **Empty lists use `.empty-state`** with one `.btn-primary` pointing at the next step (for example Explore on an empty home feed) — a new member starts with nothing followed.
- **Loading uses `.skeleton` for lists and `.spinner` for a single action** (such as translating a post) — the layout stays still while content arrives.

## Theme

- **Light theme only,** using `--color-bg` for pages and `--color-bg-subtle` for secondary areas — the tokens define no dark variant, so don't invent one.
- **`--color-primary` is reserved for links and the one main action;** status colours (`--color-success`, `--color-warning`, `--color-danger`, `--color-info`) are only for status — keeps meaning consistent.
- **Use the system font stack (`--font-family-base`);** `--font-family-mono` only for code or technical identifiers — the product ships no web fonts.

## Voice and tone

- **Plain, friendly and short, in sentence case:** "New post", "Your post is live" — it is a casual social product.
- **Name the action with a verb on buttons** (Post, Send, Follow, Sign in) rather than "Submit" or "OK" — the label should say what happens.
- **Errors say what to do next,** never just what went wrong: "Choose a video under the size limit" — members fix problems faster.
- **Every visible string is a translatable string** (wrapped in `_()` in templates) — the app is localised, so copy must not be assembled from fragments.
