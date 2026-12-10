# Microblog UI guidelines

## Navigation

- The main navigation has these items, in this order: **Home** (`home`), **Explore** (`explore`), **Messages** (`messages`), **Profile** (`profile`) — they mirror the existing top bar, so returning users find everything where it was.
- **New post** is a primary `.btn .btn-primary` in the header, not a nav item (`data-nav-key="new-post"`), because posting is the product's main action and must be reachable from every screen.
- **Login** / **Logout** (`account`) sit at the far end of the header, apart from the section links, because they change session state rather than navigate content.
- Search stays a single field in the header, because Explore and Home both rely on it as a quick route to people and posts.
- Messages carries a `.badge .badge-danger` unread count, hidden when zero, because unread messages are the one thing users return for.
- On small screens the navigation collapses behind a menu button (`.btn .btn-secondary .btn-icon`), because the nav has more items than fit at phone width.
- Mark the current section with `aria-current="page"` only, because the shell styles that attribute.

## Layout and density

- Screens are a single column inside `.container` (`--size-container`), because the product is a reading feed, not a dashboard.
- Group content with `.stack` (page level) and `.stack-sm` (inside a card); use `.cluster` for rows of actions, because these keep spacing on the `--space-*` scale.
- Each post, comment and message is a `.card`, because the feed is a list of self-contained items.
- Use `.grid` only for profile or search result collections, because the feed itself should stay a single readable column.
- Keep density comfortable: controls use the default `--size-control` height, and `.btn-sm` is reserved for secondary actions inside a card (e.g. delete a comment), because primary touch targets should stay large on phones.

## Component usage

- One `.btn-primary` per view (Post, Save, Sign in); everything else is `.btn-secondary` or `.btn-ghost`, because the primary action should be obvious.
- Destructive actions (delete post, delete account) use `.btn-danger` and confirm in a `.modal`, because deletion cannot be undone.
- Forms use `.field` with a `.field-hint` or `.field-error` and `.is-invalid` on the control, because errors should appear next to the field that caused them.
- Post and comment composition uses `.textarea`; language and similar choices use `.select`; notification preferences use `.switch`, because switches apply immediately while checkboxes wait for submit.
- Flash messages from the server render as `.alert` (info/success/warning/danger); transient confirmations such as "Post published" use `.toast`, because flashes persist across page loads and toasts do not.
- Profile sections (Posts / Followers / Following) use `.tabs`; per-post actions (edit, delete, translate) go in a `.dropdown`, because they would crowd the card header.
- Author identity uses `.avatar` (`.avatar-sm` in comments, `.avatar-lg` on profile), because the avatar is how users recognise each other.
- Follow state and counts use `.badge` or `.chip`, never custom pills, because those already carry the palette.
- Empty feeds, inboxes and search results use `.empty-state` with a single `.btn-primary` that points to the next step, because new accounts start with nothing to show.
- Loading content uses `.skeleton` for feed items and `.spinner` for in-place actions such as translation, because they match the shape of what is loading.
- Use `.drawer` for secondary panels (e.g. user popup details) and `.modal` only for confirmations, because the feed should remain visible behind lightweight panels.

## Theme

- Light theme only, with `--color-bg` surfaces and `--color-primary` as the single accent, because the existing tokens define no dark variant.
- Use the semantic colors (`--color-danger`, `--color-success`, `--color-warning`, `--color-info`) only for status, never for decoration, because users read them as meaning.
- Do not introduce new colors, radii or fonts; stay with `--font-family-base`, because the system UI font keeps the feed fast and familiar.

## Voice and tone

- Plain, friendly, first-person-neutral copy: "Post", "Follow", "Sign in" — short verbs, sentence case, because it is a casual social product.
- Use "post" (not "tweet" or "entry") and "followers" consistently, because the codebase and existing translations use these terms.
- Error messages say what to fix ("Username is already taken"), not what went wrong internally, because users are posting from phones and need quick recovery.
- Empty states are encouraging and name the next action ("Nothing here yet. Write your first post."), because they are the first impression for new users.
