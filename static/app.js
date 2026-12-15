/* Gắn sự kiện giao diện và gọi API demo RSA. */
let currentKeys = null;
let currentCipher = null;
let encryptedMessage = null;
let operationBusy = false;

/* Chỉ xử lý một yêu cầu để không trộn bản mã và khóa của hai thao tác. */
function updateButtons() {
  document.getElementById("generate").disabled = operationBusy;
  document.getElementById("encrypt").disabled = operationBusy || !currentKeys;
  document.getElementById("decrypt").disabled = operationBusy || !currentCipher;
}

function clearResults() {
  currentCipher = null;
  encryptedMessage = null;
  document.getElementById("ciphertext").textContent = "Bản mã sẽ xuất hiện ở đây";
  document.getElementById("plaintext").textContent = "Thông điệp gốc sẽ xuất hiện ở đây";
  document.getElementById("match-result").textContent = "";
}

/* Nhiệm vụ: gửi JSON tới API cục bộ, đọc kết quả và báo lỗi khi yêu cầu thất bại. */
async function api(path, body) {
  const response = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Yêu cầu thất bại.");
  return data;
}

/* Nhiệm vụ: khóa nút khi đang xử lý và khôi phục nhãn/nút sau khi hoàn tất. */
function setBusy(button, busy, label) {
  button.disabled = busy;
  button.dataset.label ||= button.textContent;
  button.textContent = busy ? label : button.dataset.label;
}

/* Nhiệm vụ: cập nhật thông báo và đèn trạng thái trên giao diện. */
function setStatus(text, active = false) {
  document.getElementById("status-text").textContent = text;
  document.getElementById("status-dot").classList.toggle("active", active);
}

/* Nhiệm vụ: yêu cầu server sinh khóa RSA rồi hiển thị khóa và trạng thái lên giao diện. */
async function generateKeys() {
  if (operationBusy) return;
  operationBusy = true;
  clearResults();
  updateButtons();
  const button = document.getElementById("generate");
  setBusy(button, true, "Đang sinh số nguyên tố...");
  setStatus("Đang tính toán", false);
  try {
    currentKeys = await api("/api/keygen", { bits: Number(document.getElementById("bits").value) });
    currentCipher = null;
    document.getElementById("public-e").textContent = currentKeys.public_key.e;
    document.getElementById("public-n").textContent = currentKeys.public_key.n;
    document.getElementById("private-d").textContent = currentKeys.private_key.d;
    document.getElementById("private-n").textContent = currentKeys.private_key.n;
    document.getElementById("key-info").innerHTML = `<span>p · ${currentKeys.details.p.length * 4} bit</span><span>q · ${currentKeys.details.q.length * 4} bit</span><span>n · ${currentKeys.details.bits} bit</span>`;
    document.getElementById("key-info").classList.remove("hidden");
    document.getElementById("encrypt").disabled = false;
    document.getElementById("decrypt").disabled = true;
    document.getElementById("ciphertext").textContent = "Bản mã sẽ xuất hiện ở đây";
    document.getElementById("plaintext").textContent = "Thông điệp gốc sẽ xuất hiện ở đây";
    setStatus("Khóa đã sẵn sàng", true);
  } catch (error) { setStatus(error.message); }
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
  try {
    const data = await api("/api/encrypt", { message, public_key: currentKeys.public_key });
    currentCipher = data.ciphertext;
    encryptedMessage = message;
    document.getElementById("ciphertext").textContent = `[${currentCipher.join(", ")}]`;
    document.getElementById("decrypt").disabled = false;
    setStatus("Đã mã hóa thông điệp", true);
  } catch (error) { setStatus(error.message); }
  finally { setBusy(button, false); operationBusy = false; updateButtons(); }
}

/* Nhiệm vụ: gửi bản mã cùng khóa riêng để giải mã và hiện lại thông điệp gốc. */
async function decryptMessage() {
  if (!currentKeys || !currentCipher || operationBusy) return;
  operationBusy = true;
  updateButtons();
  document.getElementById("plaintext").textContent = "Đang giải mã...";
  document.getElementById("match-result").textContent = "";
  const button = document.getElementById("decrypt");
  setBusy(button, true, "Đang giải mã...");
  try {
    const data = await api("/api/decrypt", { ciphertext: currentCipher, private_key: currentKeys.private_key });
    document.getElementById("plaintext").textContent = data.message;
    document.getElementById("match-result").textContent = data.message === encryptedMessage
      ? "Khớp với thông điệp ban đầu" : "Không khớp";
    setStatus("Giải mã thành công", true);
  } catch (error) {
    document.getElementById("plaintext").textContent = "Không thể giải mã.";
    setStatus(error.message);
  }
  finally { setBusy(button, false); operationBusy = false; updateButtons(); }
}

/* Nhiệm vụ: chép khóa công khai hoặc khóa riêng đang hiển thị vào clipboard. */
async function copyKey(kind) {
  if (!currentKeys) return;
  const key = kind === "public" ? currentKeys.public_key : currentKeys.private_key;
  await navigator.clipboard.writeText(JSON.stringify(key, null, 2));
  setStatus(`Đã sao chép khóa ${kind === "public" ? "công khai" : "riêng"}`, true);
}

/* Nhiệm vụ: nối các nút giao diện với hàm tạo khóa, mã hóa, giải mã và sao chép. */
document.getElementById("generate").addEventListener("click", generateKeys);
document.getElementById("encrypt").addEventListener("click", encryptMessage);
document.getElementById("decrypt").addEventListener("click", decryptMessage);
document.querySelectorAll(".copy").forEach(button => button.addEventListener("click", () => copyKey(button.dataset.copy)));
