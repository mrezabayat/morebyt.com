// POST /api/review  {token, action: "view" | "approve" | "hide" | "delete"}
// For the link in the notification email: the token opens one comment, without ADMIN_KEY.
import { ACTIONS, json, readJson, withTable } from "../../lib/comments.js";
import { checkReview } from "../../lib/notify.js";

export async function onRequestPost({ request, env }) {
  const data = await readJson(request);
  const id = data && (await checkReview(env, data.token));
  if (!id) return json({ error: "This link is not valid or has expired." }, 401);
  if (!env.DB) return json({ error: "The DB binding is missing." }, 503);

  if (data.action !== "view") {
    if (!Object.hasOwn(ACTIONS, data.action)) return json({ error: "Bad request." }, 400);
    const r = await withTable(env.DB, () => env.DB.prepare(ACTIONS[data.action]).bind(id).run());
    if (!r.meta.changes) return json({ error: "That comment no longer exists." }, 404);
    if (data.action === "delete") return json({ comment: null });
  }
  const comment = await withTable(env.DB, () =>
    env.DB.prepare("SELECT id, post, name, body, status, created FROM comments WHERE id = ?").bind(id).first());
  return comment ? json({ comment }) : json({ error: "That comment no longer exists." }, 404);
}
