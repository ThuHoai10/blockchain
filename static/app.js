/* Gắn sự kiện giao diện và gọi API demo RSA. */
let currentKeys = null;
let currentCipher = null;
let encryptedMessage = null;
let operationBusy = false;
let encryptionMetrics = null;
let decryptionMetrics = null;
let decryptedMessage = null;

/* Đếm code point, không dùng string.length vì emoji có thể chiếm hai đơn vị UTF-16. */
function updateInputCount() {
  const message = document.getElementById("message").value;
  document.getElementById("input-count").textContent = `${Array.from(message).length} ký tự Unicode · ${new TextEncoder().encode(message).length} byte UTF-8`;
}

function setPrivateVisibility(visible) {
  document.getElementById("private-values").hidden = !visible;
  document.getElementById("private-placeholder").hidden = visible;
  const button = document.getElementById("toggle-private");
  button.setAttribute("aria-expanded", String(visible));
  button.textContent = visible ? "Ẩn khóa" : "Hiện khóa";
}

function togglePrivateKey() {
  if (!currentKeys || operationBusy) return;
  setPrivateVisibility(document.getElementById("private-values").hidden);
}

function setCipherExpanded(expanded) {
  document.getElementById("ciphertext").classList.toggle("expanded", expanded);
  const button = document.getElementById("toggle-cipher");
  button.setAttribute("aria-expanded", String(expanded));
  button.textContent = expanded ? "Thu gọn bản mã" : "Mở rộng bản mã";
}

function toggleCiphertext() {
  if (!currentCipher || operationBusy) return;
  setCipherExpanded(document.getElementById("toggle-cipher").getAttribute("aria-expanded") !== "true");
}

function renderMatch(message = null) {
  const matched = message !== null && message === encryptedMessage;
  const state = message === null ? "idle" : matched ? "success" : "warning";
  document.getElementById("match-result").dataset.state = state;
  document.getElementById("match-result").textContent = message === null ? ""
    : matched ? "✓ Thông điệp khôi phục khớp với thông điệp ban đầu." : "! Không khớp với thông điệp ban đầu.";
  document.getElementById("metric-match").dataset.state = state;
  document.getElementById("metric-match").textContent = message === null ? "Chưa đối chiếu" : matched ? "✓ Khớp" : "! Không khớp";
}

/* Số nguyên lớn luôn là chuỗi/BigInt, không qua Number. 0 có độ dài bit 0. */
function getBitLength(value) {
  if (typeof value !== "bigint" && !(typeof value === "string" && /^[0-9]+$/.test(value))) {
    throw new Error("Giá trị phải là chuỗi số nguyên không âm hoặc BigInt.");
  }
  const number = BigInt(value);
  if (number < 0n) throw new Error("Giá trị phải không âm.");
  return number === 0n ? 0 : number.toString(2).length;
}

function formatTime(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0
    ? `${value.toFixed(3)} ms` : "—";
}

/* Chỉ hiển thị dữ liệu backend đo được; dấu — nghĩa là chưa có phép đo. */
function renderMetrics() {
  const values = {
    "metric-key-bits": currentKeys ? `${getBitLength(currentKeys.public_key.n)} bit` : "—",
    "metric-characters": encryptionMetrics?.character_count ?? "—",
    "metric-bytes": encryptionMetrics?.utf8_byte_count ?? "—",
    "metric-cipher-count": encryptionMetrics?.ciphertext_count ?? "—",
    "metric-keygen": formatTime(currentKeys?.details.generation_time_ms),
    "keygen-time": formatTime(currentKeys?.details.generation_time_ms),
    "metric-encryption": formatTime(encryptionMetrics?.encryption_time_ms),
    "metric-decryption": formatTime(decryptionMetrics?.decryption_time_ms),
    "metric-total": encryptionMetrics && decryptionMetrics
      ? formatTime(encryptionMetrics.encryption_time_ms + decryptionMetrics.decryption_time_ms) : "—",
  };
  Object.entries(values).forEach(([id, value]) => { document.getElementById(id).textContent = String(value); });
  const encryption = encryptionMetrics?.encryption_time_ms;
  const decryption = decryptionMetrics?.decryption_time_ms;
  const maximum = Math.max(encryption || 0, decryption || 0);
  for (const [name, value] of [["encryption", encryption], ["decryption", decryption]]) {
    document.getElementById(`bar-${name}`).style.width = maximum > 0 && value >= 0
      ? `${value / maximum * 100}%` : "0%";
    document.getElementById(`bar-${name}-label`).textContent = formatTime(value);
  }
}

/* Chỉ xử lý một yêu cầu để không trộn bản mã và khóa của hai thao tác. */
function updateButtons() {
  document.getElementById("generate").disabled = operationBusy;
  document.getElementById("encrypt").disabled = operationBusy || !currentKeys;
  document.getElementById("decrypt").disabled = operationBusy || !currentCipher;
  document.getElementById("copy-cipher").disabled = operationBusy || !currentCipher;
  document.getElementById("copy-plaintext").disabled = operationBusy || decryptedMessage === null;
  document.getElementById("toggle-private").disabled = operationBusy || !currentKeys;
  document.getElementById("toggle-cipher").disabled = operationBusy || !currentCipher;
  document.querySelectorAll(".copy").forEach(button => { button.disabled = operationBusy || !currentKeys; });
}

function clearResults() {
  currentCipher = null;
  encryptedMessage = null;
  decryptedMessage = null;
  encryptionMetrics = null;
  decryptionMetrics = null;
  document.getElementById("ciphertext").textContent = "Bản mã sẽ xuất hiện ở đây";
  document.getElementById("plaintext").textContent = "Thông điệp gốc sẽ xuất hiện ở đây";
  renderMatch();
  setCipherExpanded(false);
  renderMetrics();
}

/* Nhiệm vụ: gửi JSON tới API cục bộ, đọc kết quả và báo lỗi khi yêu cầu thất bại. */
async function api(path, body) {
  let response;
  try { response = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }); }
  catch { throw new Error("Không thể kết nối máy chủ. Vui lòng kiểm tra kết nối và thử lại."); }
  let data;
  try { data = await response.json(); }
  catch { throw new Error("Máy chủ trả phản hồi JSON không hợp lệ."); }
  if (!response.ok) throw new Error(data.error || "Yêu cầu thất bại.");
  return data;
}

/* Nhiệm vụ: khóa nút khi đang xử lý và khôi phục nhãn/nút sau khi hoàn tất. */
function setBusy(button, busy, label) {
  button.disabled = busy;
  button.setAttribute("aria-busy", String(busy));
  button.dataset.label ||= button.textContent;
  button.textContent = busy ? label : button.dataset.label;
}

/* Nhiệm vụ: cập nhật thông báo và đèn trạng thái trên giao diện. */
function setStatus(text, active = false, state = active ? "success" : "idle") {
  document.getElementById("status-text").textContent = text;
  document.getElementById("status-dot").classList.toggle("active", active);
  document.getElementById("operation-status").dataset.state = state;
  document.getElementById("status-dot").textContent = state === "error" || state === "warning" ? "!"
    : state === "success" ? "✓" : state === "busy" ? "…" : "i";
}

/* Nhiệm vụ: yêu cầu server sinh khóa RSA rồi hiển thị khóa và trạng thái lên giao diện. */
async function generateKeys() {
  if (operationBusy) return;
  operationBusy = true;
  currentKeys = null;
  setPrivateVisibility(false);
  ["public-e", "public-n", "private-d", "private-n"].forEach(id => {
    document.getElementById(id).textContent = "Chưa có khóa";
  });
  document.getElementById("key-info").classList.add("hidden");
  clearResults();
  updateButtons();
  const button = document.getElementById("generate");
  setBusy(button, true, "Đang sinh số nguyên tố...");
  setStatus("Đang sinh cặp khóa RSA. Vui lòng chờ…", false, "busy");
  try {
    currentKeys = await api("/api/keygen", { bits: Number(document.getElementById("bits").value) });
    currentCipher = null;
    document.getElementById("public-e").textContent = currentKeys.public_key.e;
    document.getElementById("public-n").textContent = currentKeys.public_key.n;
    document.getElementById("private-d").textContent = currentKeys.private_key.d;
    document.getElementById("private-n").textContent = currentKeys.private_key.n;
    document.getElementById("key-info").innerHTML = `<span>p · ${getBitLength(currentKeys.details.p)} bit</span><span>q · ${getBitLength(currentKeys.details.q)} bit</span><span>n · ${getBitLength(currentKeys.public_key.n)} bit</span>`;
    document.getElementById("key-info").classList.remove("hidden");
    document.getElementById("encrypt").disabled = false;
    document.getElementById("decrypt").disabled = true;
    document.getElementById("ciphertext").textContent = "Bản mã sẽ xuất hiện ở đây";
    document.getElementById("plaintext").textContent = "Thông điệp gốc sẽ xuất hiện ở đây";
    renderMetrics();
    setStatus("Khóa đã sẵn sàng", true);
  } catch (error) { setStatus(error.message, false, "error"); }
  finally { setBusy(button, false); operationBusy = false; updateButtons(); }
}

/* Nhiệm vụ: gửi thông điệp cùng khóa công khai để mã hóa, sau đó hiển thị bản mã. */
async function encryptMessage() {
  if (!currentKeys || operationBusy) return;
  operationBusy = true;
  clearResults();
  updateButtons();
  const message = document.getElementById("message").value;
  const button = document.getElementById("encrypt");
  setBusy(button, true, "Đang mã hóa...");
  setStatus("Đang mã hóa thông điệp…", false, "busy");
  try {
    const data = await api("/api/encrypt", { message, public_key: currentKeys.public_key });
    currentCipher = data.ciphertext;
    encryptedMessage = message;
    encryptionMetrics = data.metrics || null;
    renderMetrics();
    document.getElementById("ciphertext").textContent = `[${currentCipher.join(", ")}]`;
    document.getElementById("decrypt").disabled = false;
    setStatus("Đã mã hóa thông điệp", true);
  } catch (error) { setStatus(error.message, false, "error"); }
  finally { setBusy(button, false); operationBusy = false; updateButtons(); }
}

/* Nhiệm vụ: gửi bản mã cùng khóa riêng để giải mã và hiện lại thông điệp gốc. */
async function decryptMessage() {
  if (!currentKeys || !currentCipher || operationBusy) return;
  operationBusy = true;
  decryptedMessage = null;
  decryptionMetrics = null;
  renderMetrics();
  updateButtons();
  document.getElementById("plaintext").textContent = "Đang giải mã...";
  renderMatch();
  const button = document.getElementById("decrypt");
  setBusy(button, true, "Đang giải mã...");
  setStatus("Đang giải mã bản mã…", false, "busy");
  try {
    const data = await api("/api/decrypt", { ciphertext: currentCipher, private_key: currentKeys.private_key });
    document.getElementById("plaintext").textContent = data.message;
    decryptedMessage = data.message;
    decryptionMetrics = data.metrics || null;
    renderMetrics();
    renderMatch(data.message);
    const matched = data.message === encryptedMessage;
    setStatus(matched ? "Giải mã hoàn tất. Thông điệp đã được khôi phục chính xác." : "Đã giải mã nhưng thông điệp không khớp với bản gốc.", matched, matched ? "success" : "warning");
  } catch (error) {
    document.getElementById("plaintext").textContent = "Không thể giải mã.";
    setStatus(error.message, false, "error");
  }
  finally { setBusy(button, false); operationBusy = false; updateButtons(); }
}

/* Nhiệm vụ: chép khóa công khai hoặc khóa riêng đang hiển thị vào clipboard. */
async function copyKey(kind) {
  if (!currentKeys || operationBusy) return;
  const key = kind === "public" ? currentKeys.public_key : currentKeys.private_key;
  await copyText(JSON.stringify(key, null, 2), `khóa ${kind === "public" ? "công khai" : "riêng"}`);
}

async function copyText(text, label) {
  try {
    await navigator.clipboard.writeText(text);
    setStatus(`Đã sao chép ${label}`, true);
  } catch { setStatus("Không thể sao chép. Vui lòng cho phép truy cập clipboard hoặc chọn văn bản thủ công.", false, "error"); }
}

/* Nhiệm vụ: nối các nút giao diện với hàm tạo khóa, mã hóa, giải mã và sao chép. */
document.getElementById("generate").addEventListener("click", generateKeys);
document.getElementById("encrypt").addEventListener("click", encryptMessage);
document.getElementById("decrypt").addEventListener("click", decryptMessage);
document.getElementById("message").addEventListener("input", updateInputCount);
document.getElementById("toggle-private").addEventListener("click", togglePrivateKey);
document.getElementById("toggle-cipher").addEventListener("click", toggleCiphertext);
document.querySelectorAll(".copy").forEach(button => button.addEventListener("click", () => copyKey(button.dataset.copy)));
document.getElementById("copy-cipher").addEventListener("click", () => {
  if (currentCipher && !operationBusy) copyText(JSON.stringify(currentCipher), "bản mã");
});
document.getElementById("copy-plaintext").addEventListener("click", () => {
  if (decryptedMessage !== null && !operationBusy) copyText(decryptedMessage, "văn bản giải mã");
});
renderMetrics();
updateInputCount();
setPrivateVisibility(false);
setCipherExpanded(false);
updateButtons();
