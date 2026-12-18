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
      dataset: {}, style: {}, hidden: false, attributes: {},
      classList: { toggle() {}, remove() {}, add() {} }, addEventListener() {},
      setAttribute(name, value) { this.attributes[name] = value; },
      getAttribute(name) { return this.attributes[name]; },
    });
    return elements.get(id);
  };
  const requests = [];
  const replies = [];
  const context = vm.createContext({
    TextEncoder,
    navigator: { clipboard: { writeText: async () => {} } },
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
  assert.equal(element("match-result").textContent, "✓ Thông điệp khôi phục khớp với thông điệp ban đầu.");
  replies.push({ message: "Khác" });
  await context.decryptMessage();
  assert.equal(element("match-result").textContent, "! Không khớp với thông điệp ban đầu.");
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
  assert.equal(element("match-result").textContent, "✓ Thông điệp khôi phục khớp với thông điệp ban đầu.");
});

test("Lỗi sinh khóa và mã hóa không để lại bản mã cũ có thể giải mã", async () => {
  const { context, element, replies, keys } = setup();
  replies.push(keys);
  await context.generateKeys();
  for (const operation of ["generateKeys", "encryptMessage"]) {
    // Mỗi trường hợp bắt đầu từ khóa hợp lệ; lỗi sinh khóa nay cũng xóa khóa cũ.
    replies.push(keys);
    await context.generateKeys();
    replies.push({ ciphertext: ["2790"] });
    await context.encryptMessage();
    replies.push(() => { throw new Error("Lỗi thử nghiệm"); });
    await context[operation]();
    assert.equal(element("decrypt").disabled, true);
    assert.equal(element("match-result").textContent, "");
    assert.equal(element("generate").disabled, false);
  }
});

test("Độ dài bit chính xác và không nhận Number có thể mất độ chính xác", () => {
  const { context } = setup();
  assert.equal(context.getBitLength("0"), 0);
  assert.equal(context.getBitLength("1"), 1);
  assert.equal(context.getBitLength("255"), 8);
  assert.equal(context.getBitLength("256"), 9);
  for (const bits of [256, 384, 512, 768, 1024, 2048]) {
    assert.equal(context.getBitLength(((1n << BigInt(bits)) - 1n).toString()), bits);
    assert.equal(context.getBitLength(1n << BigInt(bits)), bits + 1);
  }
  for (const value of ["", "abc", "-1", -1n, "1.5", "0xff", 9007199254740993, null, true]) {
    assert.throws(() => context.getBitLength(value));
  }
});

test("Hiển thị p, q, n chính xác cho cả bốn cỡ khóa", async () => {
  const { context, element, replies } = setup();
  for (const bits of [512, 768, 1024, 2048]) {
    const p = ((1n << BigInt(bits / 2)) - 1n).toString();
    const n = ((1n << BigInt(bits)) - 1n).toString();
    replies.push({ public_key: { n, e: "65537" }, private_key: { n, d: "17" },
      details: { p, q: p, bits, generation_time_ms: 12.345 } });
    await context.generateKeys();
    assert.match(element("key-info").innerHTML, new RegExp(`p · ${bits / 2} bit`));
    assert.match(element("key-info").innerHTML, new RegExp(`q · ${bits / 2} bit`));
    assert.match(element("key-info").innerHTML, new RegExp(`n · ${bits} bit`));
    assert.equal(element("public-n").textContent, n);
    assert.equal(element("metric-key-bits").textContent, `${bits} bit`);
    assert.equal(element("metric-keygen").textContent, "12.345 ms");
  }
});

test("Hiển thị metrics backend, phân biệt code point/UTF-8 và xóa phép đo cũ", async () => {
  const { context, element, replies, keys } = setup();
  replies.push(keys);
  await context.generateKeys();
  element("message").value = "A😀";
  const metrics = { character_count: 2, utf8_byte_count: 5, ciphertext_count: 5,
    key_bits: 12, encryption_time_ms: 0.25 };
  replies.push({ ciphertext: ["1", "2", "3", "4", "5"], metrics });
  await context.encryptMessage();
  assert.equal(element("metric-characters").textContent, "2");
  assert.equal(element("metric-bytes").textContent, "5");
  assert.equal(element("metric-cipher-count").textContent, "5");
  assert.equal(element("metric-encryption").textContent, "0.250 ms");
  replies.push({ message: "A😀", metrics: { decryption_time_ms: 2.5 } });
  await context.decryptMessage();
  assert.equal(element("metric-decryption").textContent, "2.500 ms");
  assert.equal(element("metric-total").textContent, "2.750 ms");
  assert.equal(element("bar-encryption").style.width, "10%");
  assert.equal(element("bar-decryption").style.width, "100%");
  replies.push(() => { throw new Error("Mạng lỗi"); });
  await context.decryptMessage();
  assert.equal(element("metric-decryption").textContent, "—");
  assert.equal(element("metric-total").textContent, "—");
  assert.equal(element("copy-plaintext").disabled, true);
  replies.push(() => { throw new Error("Mạng lỗi"); });
  await context.encryptMessage();
  assert.equal(element("metric-encryption").textContent, "—");
  assert.equal(element("metric-bytes").textContent, "—");
  assert.equal(element("decrypt").disabled, true);
  replies.push(() => { throw new Error("Mạng lỗi"); });
  await context.generateKeys();
  assert.equal(element("metric-key-bits").textContent, "—");
  assert.equal(element("encrypt").disabled, true);
});

test("Lỗi HTTP và JSON không hợp lệ được hiển thị, nút được mở lại", async () => {
  const { context, element, replies } = setup();
  replies.push(() => ({ ok: false, json: async () => ({ error: "Dữ liệu không hợp lệ" }) }));
  await context.generateKeys();
  assert.equal(element("status-text").textContent, "Dữ liệu không hợp lệ");
  replies.push(() => ({ ok: false, json: async () => { throw new Error("JSON lỗi"); } }));
  await context.generateKeys();
  assert.match(element("status-text").textContent, /JSON không hợp lệ/);
  assert.equal(element("generate").disabled, false);
});

test("Clipboard bị từ chối được báo lỗi thay vì phát sinh promise chưa xử lý", async () => {
  const { context, element, replies, keys } = setup();
  const copied = [];
  context.navigator.clipboard.writeText = async text => { copied.push(text); };
  replies.push(keys);
  await context.generateKeys();
  await context.copyKey("public");
  assert.deepEqual(JSON.parse(copied[0]), keys.public_key);
  context.navigator.clipboard.writeText = async () => { throw new Error("Denied"); };
  await context.copyKey("private");
  assert.match(element("status-text").textContent, /Không thể sao chép/);
});

test("Bộ đếm khi nhập phân biệt code point và byte UTF-8, không đổi metrics lần mã hóa", async () => {
  const { context, element, replies, keys } = setup();
  element("message").value = "A😀\n";
  context.updateInputCount();
  assert.equal(element("input-count").textContent, "3 ký tự Unicode · 6 byte UTF-8");
  replies.push(keys);
  await context.generateKeys();
  replies.push({ ciphertext: ["1"], metrics: { character_count: 3, utf8_byte_count: 6, ciphertext_count: 6, encryption_time_ms: 1 } });
  await context.encryptMessage();
  element("message").value = "Đã sửa";
  context.updateInputCount();
  assert.equal(element("metric-characters").textContent, "3");
  assert.equal(element("metric-bytes").textContent, "6");
  assert.equal(element("input-count").textContent, "6 ký tự Unicode · 10 byte UTF-8");
});

test("Ẩn/hiện khóa giữ nguyên giá trị và thu gọn lại khi sinh khóa mới", async () => {
  const { context, element, replies, keys } = setup();
  assert.equal(element("toggle-private").disabled, true);
  assert.equal(element("private-values").hidden, true);
  replies.push(keys);
  await context.generateKeys();
  assert.equal(element("private-values").hidden, true);
  context.togglePrivateKey();
  assert.equal(element("private-values").hidden, false);
  assert.equal(element("toggle-private").getAttribute("aria-expanded"), "true");
  assert.equal(element("private-d").textContent, keys.private_key.d);
  context.togglePrivateKey();
  assert.equal(element("private-values").hidden, true);
  replies.push(keys);
  await context.generateKeys();
  assert.equal(element("toggle-private").getAttribute("aria-expanded"), "false");
});

test("Mở rộng bản mã không thay đổi nội dung, được reset khi mã hóa lại", async () => {
  const { context, element, replies, keys } = setup();
  assert.equal(element("toggle-cipher").disabled, true);
  replies.push(keys);
  await context.generateKeys();
  replies.push({ ciphertext: ["2790", "123"] });
  await context.encryptMessage();
  const content = element("ciphertext").textContent;
  context.toggleCiphertext();
  assert.equal(element("toggle-cipher").getAttribute("aria-expanded"), "true");
  assert.equal(element("ciphertext").textContent, content);
  context.toggleCiphertext();
  assert.equal(element("toggle-cipher").getAttribute("aria-expanded"), "false");
  replies.push(() => { throw new Error("Lỗi mạng"); });
  await context.encryptMessage();
  assert.equal(element("toggle-cipher").disabled, true);
  assert.equal(element("operation-status").dataset.state, "error");
  assert.match(element("status-text").textContent, /Không thể kết nối/);
});

test("Không khớp được cảnh báo, không báo thành công; xóa cả kết quả đối chiếu trong bảng", async () => {
  const { context, element, replies, keys } = setup();
  replies.push(keys);
  await context.generateKeys();
  replies.push({ ciphertext: ["2790"] });
  await context.encryptMessage();
  replies.push({ message: "Sai nội dung" });
  await context.decryptMessage();
  assert.equal(element("match-result").dataset.state, "warning");
  assert.equal(element("metric-match").textContent, "! Không khớp");
  assert.equal(element("operation-status").dataset.state, "warning");
  assert.match(element("status-text").textContent, /không khớp/);
  replies.push(keys);
  await context.generateKeys();
  assert.equal(element("metric-match").textContent, "Chưa đối chiếu");
  assert.equal(element("match-result").dataset.state, "idle");
  assert.equal(element("generate").getAttribute("aria-busy"), "false");
});
