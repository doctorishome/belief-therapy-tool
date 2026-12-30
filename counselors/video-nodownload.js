/* Video players without a Download choice (Dec 30, 2026, Brian's request).
   On every video player on the page, including players that appear later (members-only
   lessons and Guidelines), this hides "Download" from the player's menu and turns off the
   right-click menu on the video, so "Save video as" doesn't appear. Videos still play.
   It can't stop screen recording; no website can. */
(function () {
  function lock(v) {
    if (!v || v.__noDl) return;
    v.__noDl = true;
    try { if (v.controlsList && !v.controlsList.contains("nodownload")) v.controlsList.add("nodownload"); } catch (e) {}
    if (!/nodownload/.test(v.getAttribute("controlslist") || "")) {
      v.setAttribute("controlslist", ((v.getAttribute("controlslist") || "") + " nodownload").trim());
    }
    v.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }
  function scan(root) {
    if (!root) return;
    if (root.tagName === "VIDEO") lock(root);
    if (root.querySelectorAll) root.querySelectorAll("video").forEach(lock);
  }
  scan(document);
  new MutationObserver(function (list) {
    list.forEach(function (m) { m.addedNodes.forEach(scan); });
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
