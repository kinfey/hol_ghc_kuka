const zh = document.documentElement.lang === "zh-CN";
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
