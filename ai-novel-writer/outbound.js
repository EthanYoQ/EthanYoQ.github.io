(() => {
  const pages = new Map([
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

  function report(event) {
    if (!event.isTrusted || (event.type === "auxclick" && event.button !== 1)) return;
    const link = event.target.closest?.("a[href]");
    if (!link || link.origin !== "https://github.com") return;
    const parts = link.pathname.toLowerCase().split("/");
    if (parts[1] !== "ethanyoq" || parts[2] !== "pagekin") return;
    const category = !parts[3] ? "repository" : ["releases", "discussions", "issues"].includes(parts[3]) ? parts[3] : "source";
    const query = new URLSearchParams({ page, to: category });
    fetch("/ai-novel-writer/outbound.html?" + query, {
      credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store", keepalive: true
    }).catch(() => {});
  }
  document.addEventListener("click", report, true);
  document.addEventListener("auxclick", report, true);
})();
