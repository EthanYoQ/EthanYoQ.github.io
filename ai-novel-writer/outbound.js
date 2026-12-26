(() => {
  const pages = new Map([
    ["/ai-novel-writer/chapter-file-assembler/", "chapter-file-assembler-zh"],
    ["/ai-novel-writer/private-draft-models/", "private-draft-models-zh"],
    ["/ai-novel-writer/beta-reader-packet/", "beta-reader-packet-zh"],
    ["/en/ai-novel-writer/chapter-file-assembler/", "chapter-file-assembler-en"],
    ["/en/ai-novel-writer/private-draft-models/", "private-draft-models-en"],
    ["/en/ai-novel-writer/beta-reader-packet/", "beta-reader-packet-en"],
    ["/ai-novel-writer/workbench/heading-audit/", "heading-audit-zh"],
    ["/ai-novel-writer/workbench/number-headings/", "number-headings-zh"],
    ["/ai-novel-writer/workbench/scene-blueprint/", "scene-blueprint-zh"],
    ["/ai-novel-writer/workbench/custody-ledger/", "custody-ledger-zh"],
    ["/ai-novel-writer/workbench/character-knowledge/", "character-knowledge-zh"],
    ["/ai-novel-writer/workbench/timeline-order/", "timeline-order-zh"],
    ["/ai-novel-writer/workbench/thread-payoffs/", "thread-payoffs-zh"],
    ["/ai-novel-writer/workbench/revision-comparison/", "revision-comparison-zh"],
    ["/ai-novel-writer/workbench/revision-brief/", "revision-brief-zh"],
    ["/ai-novel-writer/workbench/export-order/", "export-order-zh"],
    ["/en/ai-novel-writer/workbench/heading-audit/", "heading-audit-en"],
    ["/en/ai-novel-writer/workbench/number-headings/", "number-headings-en"],
    ["/en/ai-novel-writer/workbench/scene-blueprint/", "scene-blueprint-en"],
    ["/en/ai-novel-writer/workbench/custody-ledger/", "custody-ledger-en"],
    ["/en/ai-novel-writer/workbench/character-knowledge/", "character-knowledge-en"],
    ["/en/ai-novel-writer/workbench/timeline-order/", "timeline-order-en"],
    ["/en/ai-novel-writer/workbench/thread-payoffs/", "thread-payoffs-en"],
    ["/en/ai-novel-writer/workbench/revision-comparison/", "revision-comparison-en"],
    ["/en/ai-novel-writer/workbench/revision-brief/", "revision-brief-en"],
    ["/en/ai-novel-writer/workbench/export-order/", "export-order-en"],
    ["/ai-novel-writer/", "product-zh"],
    ["/en/ai-novel-writer/", "product-en"],
    ["/ai-novel-writer/demo/", "demo-zh"],
    ["/ai-novel-writer/chapter-blueprint/", "blueprint-zh"],
    ["/en/ai-novel-writer/chapter-continuity/", "continuity-en"],
    ["/ai-novel-writer/watch/selection-tools/", "selection-zh"],
    ["/en/ai-novel-writer/watch/grayglass/", "grayglass-en"]
  ]);
  const page = pages.get(location.pathname.replace(/index\.html$/, ""));
  if (!page || navigator.globalPrivacyControl || navigator.doNotTrack === "1") return;

  // Keep attribution in this document only. Never send raw URLs or user IDs.
  function source() {
    const params = new URLSearchParams(location.search);
    const from = params.get("utm_source");
    const campaign = params.get("utm_campaign");
    if (params.get("qa") === "pk70mobile") return "qa";
    if (from === "x") return ["bird27", "hao27"].includes(campaign) ? campaign : "x";
    if (from === "github") {
      const allowed = new Map([
        ["release", ["auction156"]], ["wiki", ["wiki_scarf", "wiki_manual"]],
        ["discussion", ["welcome77_import", "welcome77_install"]]
      ]);
      return allowed.get(params.get("utm_medium"))?.includes(campaign) ? campaign : "github";
    }
    let host;
    try { host = new URL(document.referrer).hostname; } catch { return "other_or_unknown"; }
    if (/^(www\.)?google\.(com|[a-z]{2}|com\.[a-z]{2}|co\.[a-z]{2})$/.test(host)) return "google";
    if (host === "bing.com" || host.endsWith(".bing.com")) return "bing";
    if (["x.com", "t.co", "twitter.com"].includes(host)) return "x";
    if (["github.com", "www.github.com"].includes(host)) return "github";
    return ["orz.md", "www.orz.md"].includes(host) ? "internal" : "other_or_unknown";
  }
  const src = source();
  const started = Date.now();
  let clicked = false;

  function report(event) {
    if (!event.isTrusted || (event.type === "auxclick" && event.button !== 1)) return;
    const link = event.target.closest?.("a[href]");
    if (!link || link.origin !== "https://github.com") return;
    const parts = link.pathname.toLowerCase().split("/");
    if (parts[1] !== "ethanyoq" || parts[2] !== "pagekin") return;
    const category = !parts[3] ? "repository" : ["releases", "discussions", "issues"].includes(parts[3]) ? parts[3] : "source";
    send(category);
  }
  function send(category) {
    const elapsed = Date.now() - started;
    const phase = category === "view" ? "view" :
      elapsed < 0 || elapsed > 1800000 ? "late" : clicked ? "repeat" : "first";
    if (category !== "view") clicked = true;
    const query = new URLSearchParams({ page, to: category, src, phase });
    fetch("/ai-novel-writer/outbound.html?" + query, {
      credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store", keepalive: true
    }).catch(() => {});
  }
  document.addEventListener("submit", (event) => {
    if (event.isTrusted && event.target.matches('#issue-search form') &&
        event.target.action === "https://github.com/EthanYoQ/Pagekin/issues") send("issues");
  }, true);
  document.addEventListener("click", report, true);
  document.addEventListener("auxclick", report, true);
  if (document.prerendering) {
    document.addEventListener("prerenderingchange", () => send("view"), { once: true });
  } else {
    send("view");
  }
})();
