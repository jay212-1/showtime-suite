// Download buttons from the GitHub releases of each app. Every system gets the
// newest release that has a file for it, as in the launcher: one computer may
// publish later than the other. The visitor's own system comes first.
// Without JavaScript, or when GitHub does not answer, the buttons open the
// release page.
(function () {
  "use strict";

  function system() {
    var p = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "";
    var ua = navigator.userAgent || "";
    // Phones and tablets cannot run the apps: no system is preferred there.
    if (/Android|iPhone|iPad|Mobile/i.test(ua) || (navigator.maxTouchPoints > 1 && /Mac/i.test(p))) return "";
    if (/Mac/i.test(p + ua)) return "macos";
    if (/Win/i.test(p + ua)) return "windows";
    if (/Linux|X11/i.test(p + ua)) return "linux";
    return "";
  }
  function fits(name, rule) {
    return (!rule.prefix || name.indexOf(rule.prefix) === 0) &&
      (!rule.match || name.indexOf(rule.match) === 0) &&
      name.slice(-rule.suffix.length) === rule.suffix;
  }
  /** The newest release with a file for this rule. */
  function find(releases, rule) {
    for (var i = 0; i < releases.length; i++) {
      var assets = releases[i].assets || [];
      for (var k = 0; k < assets.length; k++) {
        if (fits(assets[k].name, rule)) return { file: assets[k], version: number(releases[i]) };
      }
    }
    return null;
  }
  function number(release) { return String(release.tag_name || "").replace(/^v/, ""); }
  function mb(bytes) { return (bytes / 1048576).toFixed(bytes < 10485760 ? 1 : 0) + " MB"; }

  var mine = system();
  document.querySelectorAll(".downloads").forEach(function (box) {
    var status = box.querySelector(".ver [role=status]");
    var first = mine && box.querySelector('[data-os="' + mine + '"]');
    if (first) {
      first.classList.add("main");
      first.querySelector(".word").textContent = "Download for " + first.textContent;
      first.parentNode.insertBefore(first, first.parentNode.firstChild);
    }
    fetch("https://api.github.com/repos/" + box.dataset.releases + "/releases?per_page=20", {
      headers: { Accept: "application/vnd.github+json" }
    }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (all) {
      var releases = all.filter(function (r) { return !r.draft && !r.prerelease; });
      if (!releases.length) throw new Error("no release");
      box.querySelectorAll("[data-rule]").forEach(function (a) {
        var hit = find(releases, JSON.parse(a.dataset.rule));
        if (!hit) return; // stays a link to the release page
        a.href = hit.file.browser_download_url;
        var meta = document.createElement("small");
        meta.textContent = hit.version + " · " + mb(hit.file.size);
        a.querySelector(".word").appendChild(meta);
      });
      status.textContent = "Newest version: " + number(releases[0]) + ".";
    }).catch(function () {
      status.textContent = "GitHub did not answer. The buttons open the release page.";
    });
  });
})();
