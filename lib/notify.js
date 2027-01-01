// Emails the site owner about a new comment, with a signed link that opens just that comment.
// Optional settings on the Pages project (without all three, no email is sent):
//   EMAIL_TO       your address, verified under Email Routing > Destination Addresses
//   CF_ACCOUNT_ID  the Cloudflare account id
//   EMAIL_TOKEN    secret: an API token with "Email Sending: Edit"; it also signs the links,
//                  so replacing it cancels the links in older emails

const FROM = { address: "comments@morebyt.com", name: "morebyt.com comments" };
const LINK_DAYS = 30;
const MAX_PER_HOUR = 20; // past this, comments still wait on /comments-admin/, without an email

const enc = new TextEncoder();
const hmacKey = (env) =>
  crypto.subtle.importKey("raw", enc.encode(env.EMAIL_TOKEN), { name: "HMAC", hash: "SHA-256" }, false, ["sign", "verify"]);
const message = (id, exp) => enc.encode(`comment-review:${id}:${exp}`);
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");

/** "<comment id>.<expiry, unix seconds>.<signature>" */
export async function signReview(env, id) {
  const exp = Math.floor(Date.now() / 1000) + LINK_DAYS * 86400;
  return `${id}.${exp}.${hex(await crypto.subtle.sign("HMAC", await hmacKey(env), message(id, exp)))}`;
}

/** The comment id a link was signed for, or null if it is forged or has expired. */
export async function checkReview(env, token) {
  const m = typeof token === "string" && /^(\d{1,15})\.(\d{1,12})\.([0-9a-f]{64})$/.exec(token);
  if (!m || !env.EMAIL_TOKEN) return null;
  const sig = Uint8Array.from(m[3].match(/../g), (h) => parseInt(h, 16));
  const ok = await crypto.subtle.verify("HMAC", await hmacKey(env), sig, message(m[1], m[2]));
  return ok && Number(m[2]) > Date.now() / 1000 ? Number(m[1]) : null;
}

const esc = (s) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/** Never throws: the comment is already saved, so a failed email is only logged. */
export async function notify(env, origin, { id, post, name, body }) {
  if (!env.EMAIL_TO || !env.CF_ACCOUNT_ID || !env.EMAIL_TOKEN) return;
  try {
    const hourAgo = new Date(Date.now() - 3600e3).toISOString();
    const recent = await env.DB.prepare(
      "SELECT COUNT(*) AS n FROM (SELECT created FROM comments ORDER BY id DESC LIMIT ?) WHERE created > ?")
      .bind(MAX_PER_HOUR + 1, hourAgo).first("n");
    if (recent > MAX_PER_HOUR) return;

    // After "#", so the signature stays out of server logs and referrers.
    const link = `${origin}/comments-admin/#review=${await signReview(env, id)}`;
    const note = `The link works for this comment only, for ${LINK_DAYS} days. Anyone who has it can approve or delete the comment, so don't forward this email.`;
    const r = await fetch(`${env.EMAIL_API || "https://api.cloudflare.com/client/v4"}/accounts/${env.CF_ACCOUNT_ID}/email/sending/send`, {
      method: "POST",
      headers: { authorization: `Bearer ${env.EMAIL_TOKEN}`, "content-type": "application/json" },
      body: JSON.stringify({
        to: env.EMAIL_TO,
        from: FROM,
        subject: `New comment from ${name} on ${post}`.slice(0, 200),
        text: `${name} commented on ${origin}/blog/${post}/\n\n${body}\n\nApprove or delete it:\n${link}\n\n${note}\n`,
        html: `<div style="font:16px/1.6 system-ui,sans-serif;max-width:600px">
<p><strong dir="auto">${esc(name)}</strong> commented on <a href="${origin}/blog/${post}/">${post}</a>:</p>
<p dir="auto" style="white-space:pre-line;border:1px solid #DDE1EE;border-radius:14px;padding:14px 18px">${esc(body)}</p>
<p><a href="${link}" style="display:inline-block;background:#161B3D;color:#fff;text-decoration:none;font-weight:600;padding:12px 22px;border-radius:99px">Approve or delete</a></p>
<p style="color:#4A5176;font-size:14px">${note}</p></div>`,
      }),
    });
    if (!r.ok) console.error("Comment email failed:", r.status, (await r.text()).slice(0, 500));
  } catch (e) {
    console.error("Comment email failed:", String(e));
  }
}
