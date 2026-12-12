// FAAR Manager catch feed relay (Cloudflare Worker).
// The app posts rare catches here; this passes them on to your Discord channel.
// Your real webhook link is stored as the secret WEBHOOK in the Worker's settings, never in this code.

const KINDS = {
  rare_god: { title: "God catch!", color: 0xc000e2 },
  rare_omniscient: { title: "Omniscient catch!", color: 0xc10004 },
  rare_apex: { title: "Apex catch!", color: 0x00ceec },
  rare_transcendent: { title: "Transcendent catch!", color: 0xee7503 },
  rare_paradox: { title: "Paradox catch!", color: 0xd39d05 },
  dracula: { title: "Dracula!", color: 0xb0122b },
};
// Tiers that are accepted but not posted (too common for the channel). Remove a name to post it again.
const MUTED = new Set(["rare_god"]);
const PER_IP_PER_MIN = 6;      // one account rarely catches more than this in a minute
const ALL_PER_MIN = 60;        // safety cap for everyone together
const MAX_IMAGE = 1_500_000;   // bytes

const hits = new Map();        // ip -> [timestamps]  (per Worker instance; good enough to stop floods)
let all = [];

function limited(ip) {
  const now = Date.now();
  all = all.filter((t) => now - t < 60_000);
  const mine = (hits.get(ip) || []).filter((t) => now - t < 60_000);
  if (mine.length >= PER_IP_PER_MIN || all.length >= ALL_PER_MIN) return true;
  mine.push(now); all.push(now); hits.set(ip, mine);
  if (hits.size > 5000) hits.clear();
  return false;
}

// Plain text only: no pings, no links, no markdown tricks, short.
function clean(text, max) {
  return String(text || "")
    .replace(/@/g, "@​")
    .replace(/https?:\/\/\S+/gi, "")
    .replace(/[`*_~|>#\[\]()<]/g, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, max);
}

function reply(status, msg) {
  return new Response(JSON.stringify({ ok: status < 300, msg }), {
    status, headers: { "content-type": "application/json" },
  });
}

export default {
  async fetch(request, env) {
    if (request.method === "GET") return new Response("FAAR feed relay is running.");
    if (request.method !== "POST") return reply(405, "POST only");
    if (!env.WEBHOOK) return reply(500, "The WEBHOOK secret isn't set on this Worker.");
    if (request.headers.get("x-faar") !== "1") return reply(403, "Not from FAAR Manager.");
    const ip = request.headers.get("cf-connecting-ip") || "?";
    if (limited(ip)) return reply(429, "Slow down.");

    let form;
    try { form = await request.formData(); } catch { return reply(400, "Bad request."); }
    const kind = String(form.get("kind") || "");
    const info = KINDS[kind];
    if (!info) return reply(400, "Unknown kind.");
    if (MUTED.has(kind)) return reply(200, "Not posted (muted).");
    const user = clean(form.get("user"), 32);
    const name = clean(form.get("name"), 60);
    const detail = clean(form.get("detail"), 120);
    if (!user) return reply(400, "Missing account name.");

    const lines = [`**${user}**`];
    if (name) lines.push(`Caught **${name}**`);
    if (detail) lines.push(detail);
    // Which app version sent it, so posts from people who haven't updated stand out
    const ver = String(form.get("ver") || "");
    const footer = /^\d+(\.\d+){1,3}$/.test(ver) ? `FAAR Manager v${ver}` : "FAAR Manager (older than v1.6.2)";
    const embed = { title: info.title, description: lines.join("\n"), color: info.color,
                    footer: { text: footer }, timestamp: new Date().toISOString() };
    const payload = { username: "FAAR Catches", embeds: [embed], allowed_mentions: { parse: [] } };

    const out = new FormData();
    const img = form.get("image");
    if (img && typeof img === "object" && img.size > 0 && img.size <= MAX_IMAGE) {
      const head = new Uint8Array(await img.slice(0, 3).arrayBuffer());
      if (head[0] === 0xff && head[1] === 0xd8 && head[2] === 0xff) {   // must really be a JPEG
        embed.image = { url: "attachment://catch.jpg" };
        out.append("files[0]", new Blob([await img.arrayBuffer()], { type: "image/jpeg" }), "catch.jpg");
      }
    }
    out.append("payload_json", JSON.stringify(payload));
    const r = await fetch(env.WEBHOOK, { method: "POST", body: out });
    return r.ok ? reply(200, "Posted.") : reply(502, `Discord said ${r.status}.`);
  },
};
