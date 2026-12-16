const scenarios = JSON.parse(document.querySelector("#practice-data").textContent);
const control = id => document.querySelector(`#practice #${id}`);
const scenario = control("scenario");
const family = control("family"), arm = control("arm"), turn = control("turn");
const response = control("response"), score = control("score");

function refresh() {
  const practice = scenarios[scenario.value];
  const index = turn.selectedIndex;
  const style = arm.value === "common" ? "common" : family.value;
  const prompt = practice.messages[style][index];
  control("prompt").textContent = prompt;
  control("answer").textContent = JSON.stringify(practice.answers[index]);
  document.querySelector("#practice details").open = false;
  const first = zh ? "新会话：规则和首条证据" : "New session: policy and first evidence";
  const next = zh ? "原会话：按顺序追加，不要重发规则" : "Same session: append in order without resending the policy";
  control("boundary").textContent = `${index ? next : first} · ${prompt.length} ${zh ? "字符，不是 token" : "characters, not tokens"}`;
  response.value = "";
  score.textContent = "";
}

scenario.onchange = () => {
  turn.replaceChildren(...scenarios[scenario.value].cases.map((name, i) =>
    new Option(`${i + 1} · ${scenario.value === "code" ? "L2/" : ""}${name}`, String(i))));
  refresh();
};
for (const select of [family, arm, turn]) {
  select.onchange = () => {
    if (select !== turn) turn.selectedIndex = 0;
    refresh();
  };
}
response.oninput = () => {
  const expected = scenarios[scenario.value].answers[turn.selectedIndex];
  const raw = response.value.trim();
  if (!raw) {
    score.textContent = "";
    return;
  }
  let actual;
  try {
    actual = JSON.parse(raw);
  } catch (error) {
    score.textContent = zh ? "JSON 无效，请去掉代码围栏和说明。" : "Invalid JSON. Remove fences and commentary.";
    return;
  }
  if (!actual || JSON.stringify(Object.keys(actual).sort()) !== JSON.stringify(Object.keys(expected).sort())) {
    score.textContent = `${zh ? "必须且只能有以下字段" : "Expected exactly"}: ${Object.keys(expected).join(", ")}`;
    return;
  }
  const errors = Object.keys(expected).filter(key => JSON.stringify(actual[key]) !== JSON.stringify(expected[key]));
  score.textContent = errors.length ? `${zh ? "核对" : "Check"}: ${errors.join(", ")}` :
    (zh ? "字段值匹配。整数类型以 Python 评分为准。" : "Values match. Python checks integer types.");
};
scenario.onchange();
