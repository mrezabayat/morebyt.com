// Used by /comments-admin/. Every request needs "Authorization: Bearer <ADMIN_KEY>".
// GET  /api/admin/comments   all comments, waiting ones first
// POST /api/admin/comments   {id, action: "approve" | "hide" | "delete"}
import { isAdmin, json, readJson, withTable } from "../../../lib/comments.js";

const ACTIONS = {
  approve: "UPDATE comments SET status = 'approved' WHERE id = ?",
  hide: "UPDATE comments SET status = 'pending' WHERE id = ?",
  delete: "DELETE FROM comments WHERE id = ?",
};

export async function onRequest({ request, env }) {
  if (!(await isAdmin(request, env))) return json({ error: "Wrong key." }, 401);
  if (!env.DB) return json({ error: "The DB binding is missing." }, 503);

  if (request.method === "GET") {
    const { results } = await withTable(env.DB, () =>
      env.DB.prepare("SELECT id, post, name, body, status, created FROM comments ORDER BY status = 'pending' DESC, id DESC LIMIT 1000").all());
    return json({ comments: results });
  }
  if (request.method === "POST") {
    const data = await readJson(request);
    if (!data || !Number.isInteger(data.id) || !Object.hasOwn(ACTIONS, data.action)) return json({ error: "Bad request." }, 400);
    const r = await withTable(env.DB, () => env.DB.prepare(ACTIONS[data.action]).bind(data.id).run());
    return r.meta.changes ? json({ ok: true }) : json({ error: "That comment no longer exists." }, 404);
  }
  return json({ error: "Method not allowed." }, 405);
}
