// ---------------------------------------------------------------------------
// Practice Room (Dec 15, 2026). Appended to backend/cc-membership.web.js.
// Needs at the top of that file (added if missing):
//   import { httpClient, auth } from "@wix/essentials";
//   import wixData from "wix-data";
// A counselor interviews a practice client played by Wix's built-in AI (Claude Haiku).
// The client files live in the private CMS collection "PracticeCases" (read: Admin only),
// never on GitHub, so members can't read the answers.
// PRACTICE_OPEN_TO_MEMBERS = false: only the site owner/admin can use it (draft).
// Set it to true when Brian says the Practice Room may go to members.
// Each AI answer uses about 1 Wix AI credit from the site's monthly allowance.
const PRACTICE_OPEN_TO_MEMBERS = false;
const PRACTICE_PLAN_IDS = ["e3d1c25e-0e6e-4ced-a2c3-32af360e23df", "5bc05d5f-005d-49ad-88b3-91cd1de583e7"];
const PRACTICE_MODEL = "claude-haiku-5-5";
const PRACTICE_MAX_TURNS = 80;

async function practiceAllowed() {
  let staff = false;
  try { staff = isAdmin(await currentMember.getRoles()); } catch (e) { staff = false; }
  if (staff) return true;
  if (!PRACTICE_OPEN_TO_MEMBERS) return false;
  try {
    const list = await orders.memberListOrders();
    return ((list && list.orders) || []).some((o) => o && PRACTICE_PLAN_IDS.includes(o.planId) && (o.status === "ACTIVE" || o.statusNew === "ACTIVE"));
  } catch (e) { return false; }
}

// The list of practice clients (no private details).
export const practiceCases = webMethod(Permissions.Anyone, async () => {
  if (!(await practiceAllowed())) return { ok: false, reason: "members-only" };
  const res = await wixData.query("PracticeCases").ascending("order").limit(50).find({ suppressAuth: true });
  return { ok: true, cases: res.items.map((c) => ({ id: c._id, title: c.title, clientName: c.clientName, intro: c.intro, opening: c.opening })) };
});

// One turn of the conversation. history = [{who:'student'|'client', text}], oldest first.
export const practiceChat = webMethod(Permissions.Anyone, async (caseId, history) => {
  if (!(await practiceAllowed())) return { ok: false, reason: "members-only" };
  caseId = String(caseId || "");
  if (!/^[a-z0-9-]+$/.test(caseId)) return { ok: false, reason: "not-found" };
  let c;
  try { c = await wixData.get("PracticeCases", caseId, { suppressAuth: true }); } catch (e) { c = null; }
  if (!c || !c.caseText) return { ok: false, reason: "not-found" };
  const turns = (Array.isArray(history) ? history : []).slice(-PRACTICE_MAX_TURNS)
    .map((t) => ({ role: t && t.who === "client" ? "assistant" : "user", content: String((t && t.text) || "").slice(0, 2000) }))
    .filter((t) => t.content.trim());
  // Messages must start with the student and alternate.
  const messages = [];
  for (const t of turns) {
    if (!messages.length && t.role === "assistant") continue;
    if (messages.length && messages[messages.length - 1].role === t.role) messages[messages.length - 1].content += "\n\n" + t.content;
    else messages.push(t);
  }
  if (!messages.length || messages[messages.length - 1].role !== "user") return { ok: false, reason: "empty" };
  const system = "This is a practice room where counseling students interview a practice client. " +
    "Follow the client file below exactly. You have already greeted the student with this line: \"" + (c.opening || "") + "\"\n\n" + c.caseText;
  const request = {
    method: "POST",
    headers: { "content-type": "application/json", "anthropic-version": "2023-06-01" },
    body: JSON.stringify({ model: PRACTICE_MODEL, max_tokens: 600, system, messages }),
  };
  const url = "https://www.wixapis.com/anthropic/v1/messages";
  try {
    let res;
    try { res = await auth.elevate(httpClient.fetchWithAuth)(url, request); }
    catch (e) { res = await httpClient.fetchWithAuth(url, request); }
    const raw = await res.text();
    const data = raw ? JSON.parse(raw) : {};
    if (!res.ok) { console.error("Practice Room AI error", res.status, raw.slice(0, 300)); return { ok: false, reason: "ai-error" }; }
    if (data.usage) console.log("Practice Room AI usage", JSON.stringify(data.usage));
    const text = (data.content || []).filter((x) => x.type === "text").map((x) => x.text).join("").trim();
    return text ? { ok: true, text } : { ok: false, reason: "ai-error" };
  } catch (e) {
    console.error("Practice Room AI call failed", e);
    return { ok: false, reason: "ai-error" };
  }
});
