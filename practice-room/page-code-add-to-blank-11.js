// ---------------------------------------------------------------------------
// Practice Room v2 relay. Add to the page code of the Counselors' Room page
// (/blank-11, file ceafa.js):
// 1) At the top, next to the other imports:
import { practiceOpen, practiceSend, practicePoll, practiceReset } from 'backend/practice.web';
// 2) Inside the existing  $w('#html1').onMessage((event) => { ... })  handler,
//    add this one line near the top (after `const d = event.data;` or similar):
//        if (d && typeof d.type === 'string' && d.type.indexOf('cc-prac2-') === 0) { practiceRelay(d); return; }
// 3) Paste this function at the bottom of the page code:
async function practiceRelay(d) {
  const kind = d.type.replace('cc-prac2-', '').replace('?', '');
  let r = { ok: false, reason: 'error' };
  try {
    if (kind === 'open') r = await practiceOpen(d.caseId);
    else if (kind === 'poll') r = await practicePoll(d.caseId);
    else if (kind === 'reset') r = await practiceReset(d.caseId);
    else if (kind === 'send') r = await practiceSend(d.caseId, d.text);
  } catch (e) {
    // Wix stops waiting after about 14 seconds; the reply keeps going and is saved.
    r = { ok: false, reason: 'still-working' };
  }
  $w('#html1').postMessage(Object.assign({}, r, { type: 'cc-prac2-' + kind, reqId: d.reqId }));
}
