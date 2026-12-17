const zh = document.documentElement.lang === "zh-CN";
for (const panel of document.querySelectorAll(".calculator")) {
  const fields = [...panel.querySelectorAll("input")];
  const result = panel.querySelector("output");
  function calculate() {
    const n = Object.fromEntries(fields.map(f => [f.name, f.valueAsNumber]));
    const team = panel.dataset.kind === "team";
    if (fields.some(f => !f.validity.valid) ||
        (team ? n.volume < 1 || n.before > 100 || n.after > 100 :
          n.turns < 1 || n.hits >= n.turns || n.prefix + n.fresh > 100000)) {
      result.textContent = team
        ? (zh ? "请输入非负值，PR 至少一个，退回率不超过 100%。" : "Use nonnegative values, at least one PR and rates up to 100%.")
        : (zh ? "请求至少一次，读取次数小于请求数，单次输入最多 100000。请填写非负整数。" :
          "Use nonnegative integers, at least one request, fewer hits than requests and at most 100,000 input tokens per call.");
      return;
    }
    if (team) {
      const saved = n.volume * (n.before - n.after) / 100 * n.minutes;
      const ai = n.volume * n.credits / 100;
      const net = (saved - n.upkeep) * n.hourly / 60 - ai;
      const amount = `${net < 0 ? "-" : ""}$${Math.abs(net).toFixed(2)}`;
      result.textContent = zh
        ? `返工工时净节省 ${saved.toFixed(1)} 分钟 · 额外模型等值 $${ai.toFixed(2)}\n扣除维护和模型后的月度净价值 ${amount}`
        : `Net minutes saved on rework: ${saved.toFixed(1)} · extra AI equivalent $${ai.toFixed(2)}\nMonthly net value after upkeep and AI: ${amount}`;
    } else {
      result.textContent = [["Claude Haiku 5.5", .1, .01, .125, .5], ["GPT-5.6 Luna", .2, .02, .25, 1.2]]
        .map(([model, base, read, write, output]) => {
          const common = n.turns * (n.fresh * base + n.output * output);
          const plain = (common + n.turns * n.prefix * base) / 1000;
          const reuse = (common + n.prefix * (n.hits * read + (n.turns - n.hits) * write)) / 1000;
          const label = reuse > plain ? (zh ? "多花" : "extra") : (zh ? "节省" : "saved");
          return `${model} · $${plain.toFixed(3)} → $${reuse.toFixed(3)} · ${label} $${Math.abs(plain - reuse).toFixed(3)}`;
        }).join("\n");
    }
  }
  panel.addEventListener("input", calculate);
  calculate();
}
for (const block of document.querySelectorAll("pre")) {
  const button = document.createElement("button");
  const label = zh ? "复制" : "Copy";
  button.textContent = label;
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(block.querySelector("code").textContent);
      button.textContent = zh ? "已复制" : "Copied";
    } catch {
      button.textContent = zh ? "请手动复制" : "Copy manually";
    }
    setTimeout(() => button.textContent = label, 2000);
  };
  block.append(button);
}
