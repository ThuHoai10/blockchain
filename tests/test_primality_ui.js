/* Kiểm thử logic giao diện trang Primality Test bằng DOM/fetch giả lập. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const { test } = require("node:test");

function createMockNode(tag = "div") {
  return {
    tagName: tag,
    textContent: "",
    innerHTML: "",
    value: "",
    checked: true,
    disabled: false,
    className: "",
    title: "",
    colSpan: 1,
    dataset: {},
    children: [],
    classList: {
      classes: new Set(),
      add(...names) { names.forEach(n => this.classes.add(n)); },
      remove(...names) { names.forEach(n => this.classes.delete(n)); },
      toggle(name, force) {
        if (force) this.classes.add(name);
        else this.classes.delete(name);
      },
      contains(name) { return this.classes.has(name); },
    },
    appendChild(child) { this.children.push(child); return child; },
    append(...items) { items.forEach(i => this.children.push(i)); },
    addEventListener() {},
  };
}

function setup() {
  const elements = new Map();
  const getElementById = (id) => {
    if (!elements.has(id)) {
      const node = createMockNode();
      if (id === "number-input") node.value = "170141183460469231731687303715884105727";
      if (id === "rounds-input") node.value = "40";
      if (id === "small-primes-toggle") node.checked = true;
      elements.set(id, node);
    }
    return elements.get(id);
  };

  const requests = [];
  const replies = [];
  const context = vm.createContext({
    document: {
      getElementById,
      querySelectorAll: () => [],
      createElement: (tag) => createMockNode(tag),
    },
    fetch: async (path, options) => {
      requests.push({ path, body: JSON.parse(options.body) });
      const reply = replies.shift();
      return { ok: reply.ok !== false, json: async () => reply.data };
    },
  });

  vm.runInContext(fs.readFileSync("static/primality.js", "utf8"), context);
  return { context, getElementById, requests, replies };
}

test("Hiển thị kết quả số nguyên tố xác suất và bảng từng vòng", async () => {
  const { context, getElementById, requests, replies } = setup();
  replies.push({
    ok: true,
    data: {
      n: "1009",
      bit_length: 10,
      k_requested: 2,
      is_probable_prime: true,
      result: "có khả năng là số nguyên tố",
      reason: "Vượt qua toàn bộ 2 vòng Miller-Rabin.",
      s: 4,
      d: "63",
      rounds: [
        { round: 1, base: "15", initial_mod: "1", passed: true, status: "vượt qua" },
        { round: 2, base: "42", initial_mod: "1008", passed: true, status: "vượt qua" },
      ],
      rounds_run: 2,
      witness: null,
      small_divisor: null,
      elapsed_ms: 0.1234,
    },
  });

  getElementById("number-input").value = "1009";
  getElementById("rounds-input").value = "2";
  await context.runPrimalityCheck();

  assert.equal(requests.length, 1);
  assert.equal(requests[0].path, "/api/primality");
  assert.equal(requests[0].body.number, "1009");
  assert.equal(requests[0].body.k, 2);
  assert.equal(getElementById("verdict-badge").textContent, "có khả năng là số nguyên tố");
  assert.equal(getElementById("metric-s").textContent, "4");
  assert.equal(getElementById("metric-d").textContent, "63");
  assert.equal(getElementById("metric-rounds").textContent, "2 / 2");
  assert.equal(getElementById("rounds-body").children.length, 2);
});

test("Báo lỗi rõ ràng khi nhập rỗng hoặc k không hợp lệ mà không gọi API", async () => {
  const { context, getElementById, requests } = setup();
  getElementById("number-input").value = "   ";
  await context.runPrimalityCheck();
  assert.equal(requests.length, 0);
  assert.equal(getElementById("primality-error").classList.contains("hidden"), false);

  getElementById("number-input").value = "561";
  getElementById("rounds-input").value = "0";
  await context.runPrimalityCheck();
  assert.equal(requests.length, 0);
  assert.match(getElementById("primality-error").textContent, /Số vòng k/);
});
