/* Gắn sự kiện giao diện và gọi API demo RSA. */
let currentKeys = null;
let currentCipher = null;

/* Gửi JSON tới API cục bộ và trả về dữ liệu hoặc lỗi dễ đọc. */
async function api(path, body) {
  const response = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Yêu cầu thất bại.");
  return data;
}

/* Đưa nút về trạng thái thường sau khi tác vụ bất đồng bộ kết thúc. */
function setBusy(button, busy, label) {
  button.disabled = busy;
  button.dataset.label ||= button.textContent;
  button.textContent = busy ? label : button.dataset.label;
}

/* Hiển thị trạng thái khóa ở thanh tiêu đề của bảng điều khiển. */
function setStatus(text, active = false) {
  document.getElementById("status-text").textContent = text;
  document.getElementById("status-dot").classList.toggle("active", active);
}

/* Sinh khóa RSA và cập nhật các trường khóa trên giao diện. */
async function generateKeys() {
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
  finally { setBusy(button, false); }
}

/* Mã hóa thông điệp hiện tại bằng khóa công khai vừa sinh. */
async function encryptMessage() {
  if (!currentKeys) return;
  const button = document.getElementById("encrypt");
  setBusy(button, true, "Đang mã hóa...");
  try {
    const data = await api("/api/encrypt", { message: document.getElementById("message").value, public_key: currentKeys.public_key });
    currentCipher = data.ciphertext;
    document.getElementById("ciphertext").textContent = `[${currentCipher.join(", ")}]`;
    document.getElementById("decrypt").disabled = false;
    setStatus("Đã mã hóa thông điệp", true);
  } catch (error) { setStatus(error.message); }
  finally { setBusy(button, false); }
}

/* Giải mã bản mã đang lưu bằng khóa riêng. */
async function decryptMessage() {
  if (!currentKeys || !currentCipher) return;
  const button = document.getElementById("decrypt");
  setBusy(button, true, "Đang giải mã...");
  try {
    const data = await api("/api/decrypt", { ciphertext: currentCipher, private_key: currentKeys.private_key });
    document.getElementById("plaintext").textContent = data.message;
    setStatus("Giải mã thành công", true);
  } catch (error) { setStatus(error.message); }
  finally { setBusy(button, false); }
}

/* Sao chép cặp khóa đang chọn vào clipboard. */
async function copyKey(kind) {
  if (!currentKeys) return;
  const key = kind === "public" ? currentKeys.public_key : currentKeys.private_key;
  await navigator.clipboard.writeText(JSON.stringify(key, null, 2));
  setStatus(`Đã sao chép khóa ${kind === "public" ? "công khai" : "riêng"}`, true);
}

document.getElementById("generate").addEventListener("click", generateKeys);
document.getElementById("encrypt").addEventListener("click", encryptMessage);
document.getElementById("decrypt").addEventListener("click", decryptMessage);
document.querySelectorAll(".copy").forEach(button => button.addEventListener("click", () => copyKey(button.dataset.copy)));
