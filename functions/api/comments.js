// GET  /api/comments?post=<slug>  approved comments of one post
// POST /api/comments              {post, name, body, token}; saved as pending
import { MAX_BODY, MAX_NAME, MAX_PENDING, configured, json, readJson, withTable } from "../../lib/comments.js";
import { notify } from "../../lib/notify.js";

const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const validSlug = (s) => typeof s === "string" && s.length <= 120 && SLUG.test(s);

export async function onRequestGet({ request, env }) {
  if (!configured(env)) return json({ enabled: false });
  const post = new URL(request.url).searchParams.get("post");
  if (!validSlug(post)) return json({ error: "Unknown post." }, 400);
  const { results } = await withTable(env.DB, () =>
    env.DB.prepare("SELECT id, name, body, created FROM comments WHERE post = ? AND status = 'approved' ORDER BY id LIMIT 500")
      .bind(post).all());
  return json({ enabled: true, siteKey: env.TURNSTILE_SITE_KEY, comments: results });
}

export async function onRequestPost({ request, env, waitUntil }) {
  if (!configured(env)) return json({ error: "Comments are off at the moment." }, 503);
  const data = await readJson(request);
  if (!data) return json({ error: "That comment could not be read." }, 400);

  const name = typeof data.name === "string" ? data.name.replace(/\s+/g, " ").trim() : "";
  const body = typeof data.body === "string" ? data.body.replace(/\r\n/g, "\n").trim() : "";
  if (!validSlug(data.post)) return json({ error: "Unknown post." }, 400);
  if (!name || name.length > MAX_NAME) return json({ error: `Please enter a name of up to ${MAX_NAME} characters.` }, 400);
  if (!body || body.length > MAX_BODY) return json({ error: `Please write a comment of up to ${MAX_BODY} characters.` }, 400);

  if (!(await human(data.token, env))) {
    return json({ error: "The spam check did not pass. Please try again." }, 403);
  }
  const page = await env.ASSETS.fetch(new URL(`/blog/${data.post}/`, request.url));
  if (!page.ok) return json({ error: "Unknown post." }, 400);

  const saved = await withTable(env.DB, () =>
    env.DB.prepare(
      `INSERT INTO comments (post, name, body, created) SELECT ?, ?, ?, ?
       WHERE (SELECT COUNT(*) FROM comments WHERE status = 'pending') < ?`)
      .bind(data.post, name, body, new Date().toISOString(), MAX_PENDING).run());
  if (!saved.meta.changes) return json({ error: "Too many comments are waiting for approval. Please try again later." }, 503);
  // Sent after the reader has had their answer.
  waitUntil(notify(env, new URL(request.url).origin, { id: saved.meta.last_row_id, post: data.post, name, body }));
  return json({ ok: true }, 201);
}

async function human(token, env) {
  if (typeof token !== "string" || !token || token.length > 2048) return false;
  try {
    const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ secret: env.TURNSTILE_SECRET, response: token }),
    });
    return (await r.json()).success === true;
  } catch {
    return false;
  }
}
