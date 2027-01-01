# morebyt.com

Source for [morebyt.com](https://morebyt.com): plain HTML/CSS, no framework.

- `public/` is what Cloudflare Pages serves (no build step).
- `content/site.json` holds the text of the home page (intro, work, research, omsys, about, profile links), and of `/work`, `/research`, `/about`, `/contact`, `/projects` and `/career`. Empty `dates` and empty link `url` values are left out of the page. `scripts/update_home_videos.py` refreshes the CHIP-8 episode list on `/projects` from the YouTube playlist.
- `content/research/*.svg` are the sketches beside the papers, drawn by `tools/paper_drawings.py`. `public/assets/logos/` holds the employers' and universities' own logos.
- `content/home/le1.svg` is the home page figure: the NAFEMS LE1 benchmark solved with omsys (case in `content/home/le1/`), drawn by `tools/le1_mesh_svg.py`. `tools/build_og_home.py` renders the link preview from it.
- `scripts/build_site.py` generates the home, OMSYS, work, research, about, contact, projects, career, consulting and 404 pages; `public/assets/site.css` holds the shared design: rounded colour tiles (`.t`), one colour per topic (Work `lilac`, Research `blue`, OMSYS `yellow`, Projects `peach`, Blog `green`, About `pink`), light and dark, and a menu button under 1040px. The home page lists the 4 newest posts, so rebuild it after adding one.
- `scripts/build_roadmap.py` generates `public/career/cpp-roadmap/index.html` and `pdf/print.html`, using the header, footer and sign-up form from `build_site.py`.
- `scripts/build_blog.py` turns `content/blog/<slug>/index.md` (plus its images) into `public/blog/<slug>/`, the blog index and `public/feed.xml`.
- Each post folder can hold a `cover.svg` (line art, inlined so it follows light/dark mode) or set `cover:` / `cover_alt:` in the front matter to use its own image. The build also renders a 1200x630 `og-<hash>.png` for link previews with the local Chrome.
- Diagrams are ```` ```d2 ```` blocks in the posts (first line `# alt: ...`). The blog build renders each one twice with the D2 CLI (`brew install d2`), using `tools/d2-light.d2` and `tools/d2-dark.d2`, into `diagram-<hash>-light.svg` / `-dark.svg`; a `<picture>` element picks the right one. The SVGs are committed, so D2 is only needed when a diagram changes.
- Comments under posts: `functions/api/` holds the Cloudflare Pages Functions, `lib/comments.js` their shared code, `public/assets/comments.js` the form. New comments wait in a D1 database until approved at `/comments-admin/`. The Pages project needs a D1 binding `DB`, the variable `TURNSTILE_SITE_KEY`, and the secrets `TURNSTILE_SECRET` and `ADMIN_KEY` (16+ characters); the table is created on first use. To get an email for each new comment (`lib/notify.js`), also set `EMAIL_TO` (a verified destination address in Email Routing), `CF_ACCOUNT_ID` and the secret `EMAIL_TOKEN` (an API token with Email Sending: Edit); its link opens that one comment without the admin key. Until `DB` and the two Turnstile settings are set, the section stays hidden. To try it locally, with Turnstile's test keys: `npx wrangler@4 pages dev public --d1 DB=comments-local --binding TURNSTILE_SITE_KEY=1x00000000000000000000AA TURNSTILE_SECRET=1x0000000000000000000000000000000AA ADMIN_KEY=local-test-admin-key`.
- `content/blog/learning-list-2027/index.md` is the one-topic-a-day list. When a topic's post is up, turn its bold name into a link: `4. **[Alignment and padding](/blog/<slug>/)**: ...`, then rebuild.
- Line drawings: `!drawing[alt text](file.svg)` inlines an SVG so it follows light/dark mode (use `stroke="currentColor"`, class `acc` for amber, `t`/`m` for text).
- `pdf/print.html` is printed to the roadmap PDF with headless Chrome; the PDF itself is not committed.

```
python3 scripts/build_site.py && python3 scripts/build_roadmap.py
uv run --with markdown --with pygments python scripts/build_blog.py
```
