(() => {
  const zh = document.documentElement.lang === "zh-CN";
  const byId = (id) => document.getElementById(id);

  function download(contents, filename, type) {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([contents], { type }));
    link.download = filename;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }

  function startAssembler() {
    const input = byId("chapter-files");
    const list = byId("chapter-order");
    const status = byId("file-status");
    const build = byId("build-draft");
    const limit = 8 * 1024 * 1024;
    let chapters = [];
    let selection = 0;

    function render(focus) {
      list.replaceChildren();
      chapters.forEach((chapter, index) => {
        const row = document.createElement("li");
        row.append(document.createTextNode(chapter.title + " "));
        for (const [label, delta] of [[zh ? "上移" : "Move up", -1], [zh ? "下移" : "Move down", 1]]) {
          const move = document.createElement("button");
          const next = index + delta;
          move.type = "button";
          move.textContent = label;
          move.dataset.direction = delta;
          move.setAttribute("aria-label", label + " " + chapter.title);
          move.disabled = next < 0 || next >= chapters.length;
          move.addEventListener("click", () => {
            [chapters[index], chapters[next]] = [chapters[next], chapters[index]];
            render({ index: next, delta });
          });
          row.append(move);
        }
        list.append(row);
      });
      byId("import-proof").hidden = true;
      build.disabled = chapters.length === 0;
      if (focus) {
        const nextRow = list.children[focus.index];
        const button = nextRow.querySelector(`button[data-direction="${focus.delta}"]:enabled`) ||
          nextRow.querySelector("button:enabled");
        button?.focus();
      }
    }

    input.addEventListener("change", async () => {
      const current = ++selection;
      chapters = [];
      render();
      const files = Array.from(input.files);
      status.textContent = zh ? "正在读取副本…" : "Reading local files…";
      try {
        if (files.reduce((total, file) => total + file.size, 0) > limit) {
          throw new Error(zh ? "文件总大小须小于或等于 8 MiB。" : "Select up to 8 MiB of files in total.");
        }
        const loaded = await Promise.all(files.map(async (file) => {
          const text = new TextDecoder("utf-8", { fatal: true }).decode(await file.arrayBuffer());
          if (!/\.(txt|md)$/i.test(file.name) || !text.trim() || text.includes("\0")) {
            throw new Error(zh ? "请选择非空的 TXT 或 Markdown 文件。" : "Choose nonempty TXT or Markdown files.");
          }
          const title = file.name.replace(/\.(txt|md)$/i, "").replace(/[\r\n\u2028\u2029]/g, " ").trim();
          return { title, text: text.trim() };
        }));
        if (selection !== current) return;
        chapters = loaded;
        status.textContent = zh ? "请核对下方章节顺序。" : "Check the order below before downloading.";
      } catch (error) {
        if (selection !== current) return;
        status.textContent = error instanceof TypeError
          ? (zh ? "无法按 UTF-8 读取。请先另存编码正确的副本。" : "A file is not valid UTF-8. Convert a copy first.")
          : error.message;
      }
      render();
    });

    byId("sample-files").addEventListener("click", () => {
      selection++;
      input.value = "";
      chapters = zh ? [
        { title: "雨夜", text: "沈宁把钥匙放在柜台上，借灯看清了编号。" },
        { title: "渡口", text: "天亮前，渡口只响过一次铃。" }
      ] : [
        { title: "Night rain", text: "Mara set the key on the counter. The lamp made the number legible." },
        { title: "The ferry", text: "Before dawn, the ferry bell rang only once." }
      ];
      status.textContent = zh ? "已载入虚构练习稿。" : "Loaded two fictional chapters.";
      render();
    });

    build.addEventListener("click", () => {
      const draft = chapters.map(({ title, text }, index) => {
        const heading = zh ? `第${index + 1}章 ${title}` : `Chapter ${index + 1}: ${title}`;
        return heading + "\n\n" + text;
      }).join("\n\n");
      byId("import-proof").hidden = false;
      byId("built-count").textContent = String(chapters.length);
      download(draft + "\n", "numbered-manuscript.txt", "text/plain;charset=utf-8");
    });
  }

  function startPlanner() {
    const fields = byId("route-fields");
    const result = byId("route-result");
    const stages = zh
      ? ["默认生成模型", "分阶段生成模型", "向量模型及其回退", "重排模型"]
      : ["Default generation", "Generation overrides", "Embedding and fallback", "Reranking"];
    const options = zh
      ? ["待核实", "同一台设备", "可信局域网设备", "远端服务", "已确认未使用"]
      : ["Unverified", "This device", "Trusted LAN device", "Remote service", "Confirmed unused"];
    const values = ["unknown", "device", "lan", "remote", "unused"];

    function check() {
      const choices = Array.from(fields.querySelectorAll("select"), (select, index) => ({
        value: select.value,
        name: stages[index]
      }));
      const summary = [];
      for (const [value, prefix] of [
        ["remote", zh ? "会连接远端服务" : "Uses a remote service"],
        ["lan", zh ? "会连接另一台局域网设备" : "Uses another LAN device"],
        ["unknown", zh ? "仍待核实" : "Still unverified"]
      ]) {
        const matches = choices.filter((choice) => choice.value === value).map((choice) => choice.name);
        if (matches.length) summary.push(prefix + " · " + matches.join(zh ? "、" : ", "));
      }
      const has = (route) => choices.some((choice) => choice.value === route);
      const documentation = byId("route-help");
      const remote = has("remote") || has("unknown");
      documentation.href = remote
        ? "https://github.com/EthanYoQ/Pagekin/blob/master/" + (zh ? "README.md" : "README_en.md")
        : "https://github.com/EthanYoQ/Pagekin/wiki/Recover-a-model-connection";
      documentation.textContent = remote
        ? (zh ? "在仓库核对模型与数据说明，然后查明未确认的配置" : "Check model and data handling in the repository before using an unpublished draft")
        : (zh ? "用仓库中的连接排查步骤测试已配置的服务" : "Test the configured endpoint with the repository connection walkthrough");
      result.textContent = summary.length ? summary.join("｜") :
        (zh ? "按你填写的结果，已核实的在用模型都在本机。仍需用练习稿确认实际配置和路径。" :
        "By your entries, active checked routes stay on this device. Verify the actual configuration with a practice text.");
    }

    for (const [index, stage] of stages.entries()) {
      const label = document.createElement("label");
      const select = document.createElement("select");
      select.id = "route-" + index;
      label.htmlFor = select.id;
      label.textContent = stage;
      for (const [position, option] of options.entries()) {
        select.add(new Option(option, values[position]));
      }
      select.addEventListener("change", check);
      fields.append(label, select);
    }
    check();
  }

  function startReaderPacket() {
    const form = byId("reader-form");
    const status = byId("packet-status");
    const value = (id) => byId(id).value.trim();
    const title = () => value("packet-title").replace(/\s+/g, " ");
    const h = zh
      ? ["试读包", "试读片段", "反馈问题", "私密笔记", "请填写书名、片段和反馈问题。", "私密笔记为空。"]
      : ["Reader packet", "Excerpt", "Questions", "Private author notes", "Enter a title, an excerpt and questions.", "Private notes are empty."];
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const excerpt = value("reader-excerpt");
      const questions = value("reader-tasks");
      if (!title() || !excerpt || !questions) {
        status.textContent = h[4];
        return;
      }
      const secret = value("spoiler-phrase").toLowerCase();
      if (secret && [title(), excerpt, questions].some((part) => part.toLowerCase().includes(secret))) {
        status.textContent = zh ? "试读版含有你指定的剧透词。请修改试读内容或清空检查词后再导出。" : "Your spoiler phrase appears in the reader copy. Edit the copy or clear the check phrase to export.";
        byId("reader-next").hidden = true;
        return;
      }
      byId("reader-next").hidden = false;
      status.textContent = "";
      download(`# ${title()} · ${h[0]}\n\n## ${h[1]}\n\n${excerpt}\n\n## ${h[2]}\n\n${questions}\n`,
        "reader-packet.md", "text/markdown;charset=utf-8");
    });
    byId("save-key").addEventListener("click", () => {
      const notes = value("author-key");
      if (!notes) {
        status.textContent = h[5];
        return;
      }
      status.textContent = "";
      download(`# ${h[3]}\n\n${notes}\n`, "private-author-notes.md", "text/markdown;charset=utf-8");
    });
  }

  if (byId("chapter-file-assembler")) startAssembler();
  if (byId("private-draft-models")) startPlanner();
  if (byId("beta-reader-packet")) startReaderPacket();
})();
