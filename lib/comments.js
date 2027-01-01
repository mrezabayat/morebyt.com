// Shared by the comment endpoints in functions/api/.
// Settings on the Cloudflare Pages project:
//   DB                  D1 database binding
//   TURNSTILE_SITE_KEY  variable
//   TURNSTILE_SECRET    secret
//   ADMIN_KEY           secret, at least 16 characters; opens /comments-admin/
// The optional email settings are in notify.js.

export const MAX_NAME = 60;
export const MAX_BODY = 3000;
export const MAX_PENDING = 500; // stops a flood from filling the database

/** What the owner can do with a comment; each takes its id. */
export const ACTIONS = {
  approve: "UPDATE comments SET status = 'approved' WHERE id = ?",
  hide: "UPDATE comments SET status = 'pending' WHERE id = ?",
  delete: "DELETE FROM comments WHERE id = ?",
};

export const json = (data, status = 200) =>
  Response.json(data, { status, headers: { "cache-control": "no-store" } });

export const configured = (env) =>
  Boolean(env.DB && env.TURNSTILE_SITE_KEY && env.TURNSTILE_SECRET);

/** Runs a query, creating the table first if this is a new database. */
export async function withTable(db, query) {
  try {
    return await query();
  } catch (e) {
    if (!/no such table/i.test(String(e))) throw e;
    await db.batch([
      db.prepare(`CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post TEXT NOT NULL,
        name TEXT NOT NULL,
        body TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        created TEXT NOT NULL
      )`),
      db.prepare("CREATE INDEX IF NOT EXISTS comments_post ON comments (post, status, id)"),
      db.prepare("CREATE INDEX IF NOT EXISTS comments_status ON comments (status, id)"),
    ]);
    return await query();
  }
}

export async function readJson(request) {
  if (!(request.headers.get("content-type") || "").startsWith("application/json")) return null;
  try {
    const text = await request.text();
    if (text.length > 20000) return null;
    const data = JSON.parse(text);
    return data && typeof data === "object" ? data : null;
  } catch {
    return null;
  }
}

const sha = async (s) => new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));

/** True only if ADMIN_KEY is set, long enough, and matches the Bearer token. */
export async function isAdmin(request, env) {
  if (!env.ADMIN_KEY || env.ADMIN_KEY.length < 16) return false;
  const given = (request.headers.get("authorization") || "").replace(/^Bearer /, "");
  const [a, b] = await Promise.all([sha(given), sha(env.ADMIN_KEY)]);
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}
