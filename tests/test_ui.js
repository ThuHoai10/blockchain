/* Kiểm tra logic UI bằng DOM/fetch giả lập; không thay thế kiểm thử trình duyệt. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const { test } = require("node:test");

function setup() {
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, {
      value: id === "bits" ? "512" : "Xin chào Hưng!", textContent: "", disabled: false,
      dataset: {}, classList: { toggle() {}, remove() {} }, addEventListener() {},
    });
    return elements.get(id);
  };
  const requests = [];
  const replies = [];
  const context = vm.createContext({
    document: { getElementById: element, querySelectorAll: () => [] },
    fetch: async (path, options) => {
      requests.push({ path, body: JSON.parse(options.body) });
      const reply = replies.shift();
      if (typeof reply === "function") return reply();
      return { ok: true, json: async () => reply };
    },
  });
  vm.runInContext(fs.readFileSync("static/app.js", "utf8"), context);
  const keys = { public_key: { n: "3233", e: "17" }, private_key: { n: "3233", d: "2753" },
    details: { p: "61", q: "53", bits: 12 } };
  return { context, element, requests, replies, keys };
}

test("So sánh với thông điệp đã mã hóa dù ô nhập thay đổi, và phát hiện không khớp", async () => {
  const { context, element, replies, keys } = setup();
  replies.push(keys);
  await context.generateKeys();
  replies.push({ ciphertext: ["2790"] });
  await context.encryptMessage();
  element("message").value = "Đã sửa";
  replies.push({ message: "Xin chào Hưng!" });
  await context.decryptMessage();
  assert.equal(element("match-result").textContent, "Khớp với thông điệp ban đầu");
  replies.push({ message: "Khác" });
  await context.decryptMessage();
  assert.equal(element("match-result").textContent, "Không khớp");
  replies.push(keys);
  await context.generateKeys();
  assert.equal(element("match-result").textContent, "");
  assert.equal(element("decrypt").disabled, true);
  assert.equal(element("plaintext").textContent, "Thông điệp gốc sẽ xuất hiện ở đây");
});

test("Khóa thao tác đồng thời và chụp thông điệp trước khi chờ phản hồi", async () => {
  const { context, element, replies, requests, keys } = setup();
  replies.push(keys);
  await context.generateKeys();
  let resolve;
  replies.push(() => new Promise(done => { resolve = done; }));
  const pending = context.encryptMessage();
  element("message").value = "Sửa khi đang chờ";
  assert.equal(element("generate").disabled, true);
  await context.generateKeys();
  await context.encryptMessage();
  assert.equal(requests.length, 2);
  resolve({ ok: true, json: async () => ({ ciphertext: ["2790"] }) });
  await pending;
  replies.push({ message: "Xin chào Hưng!" });
  await context.decryptMessage();
  assert.equal(element("match-result").textContent, "Khớp với thông điệp ban đầu");
});

test("Lỗi sinh khóa và mã hóa không để lại bản mã cũ có thể giải mã", async () => {
  const { context, element, replies, keys } = setup();
  replies.push(keys);
  await context.generateKeys();
  for (const operation of ["generateKeys", "encryptMessage"]) {
    replies.push({ ciphertext: ["2790"] });
    await context.encryptMessage();
    replies.push(() => { throw new Error("Lỗi thử nghiệm"); });
    await context[operation]();
    assert.equal(element("decrypt").disabled, true);
    assert.equal(element("match-result").textContent, "");
    assert.equal(element("generate").disabled, false);
  }
});
