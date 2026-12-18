/* Gắn sự kiện giao diện trang kiểm tra tính nguyên tố Miller-Rabin (FR-02). */
let primalityBusy = false;

function setPrimalityStatus(text, active = false) {
  document.getElementById("pt-status-text").textContent = text;
  document.getElementById("pt-status-dot").classList.toggle("active", active);
}

function showPrimalityError(message) {
  const banner = document.getElementById("primality-error");
  if (!message) {
    banner.textContent = "";
    banner.classList.add("hidden");
    return;
  }
  banner.textContent = message;
  banner.classList.remove("hidden");
}

function truncateDisplay(text, maxLen = 72) {
  if (text === null || text === undefined) return "—";
  const str = String(text);
  if (str.length <= maxLen) return str;
  return `${str.slice(0, 34)}...${str.slice(-26)} (${str.length} chữ số)`;
}

function renderRoundsTable(rounds, reason) {
  const tbody = document.getElementById("rounds-body");
  tbody.innerHTML = "";
  if (!rounds || rounds.length === 0) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 4;
    td.className = "empty-cell";
    td.textContent = reason || "Không cần chạy vòng Miller-Rabin (đã kết luận ở bước tiền xử lý).";
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }

  for (const item of rounds) {
    const tr = document.createElement("tr");

    const tdRound = document.createElement("td");
    tdRound.textContent = `#${item.round}`;

    const tdBase = document.createElement("td");
    tdBase.className = "mono-wrap";
    tdBase.textContent = truncateDisplay(item.base, 80);
    tdBase.title = item.base;

    const tdInit = document.createElement("td");
    tdInit.className = "mono-wrap";
    tdInit.textContent = truncateDisplay(item.initial_mod, 80);
    tdInit.title = item.initial_mod;

    const tdStatus = document.createElement("td");
    const pill = document.createElement("span");
    pill.className = `pill ${item.passed ? "pill-pass" : "pill-fail"}`;
    pill.textContent = item.status;
    tdStatus.appendChild(pill);

    tr.append(tdRound, tdBase, tdInit, tdStatus);
    tbody.appendChild(tr);
  }
}

function renderPrimalityResult(data) {
  const verdictBox = document.getElementById("verdict-box");
  verdictBox.classList.remove("prime", "composite");
  verdictBox.classList.add(data.is_probable_prime ? "prime" : "composite");

  document.getElementById("verdict-badge").textContent = data.result;
  document.getElementById("verdict-reason").textContent = data.reason;

  document.getElementById("metric-bits").textContent = `${data.bit_length} bit`;
  document.getElementById("metric-time").textContent = `${Number(data.elapsed_ms).toFixed(4)} ms`;
  document.getElementById("metric-s").textContent = data.s !== null ? String(data.s) : "—";
  document.getElementById("metric-d").textContent = data.d !== null ? data.d : "—";
  document.getElementById("metric-rounds").textContent = `${data.rounds_run} / ${data.k_requested}`;

  if (data.witness !== null) {
    document.getElementById("metric-witness").textContent = `Cơ sở a = ${truncateDisplay(data.witness, 48)}`;
  } else if (data.small_divisor !== null) {
    document.getElementById("metric-witness").textContent = `Ước nguyên tố nhỏ p = ${data.small_divisor}`;
  } else {
    document.getElementById("metric-witness").textContent = "Không có";
  }

  if (data.is_probable_prime && data.rounds_run > 0) {
    document.getElementById("metric-error-bound").textContent = `≤ 4^(-${data.rounds_run})`;
  } else {
    document.getElementById("metric-error-bound").textContent = "0 (xác định)";
  }

  renderRoundsTable(data.rounds, data.reason);
}

async function runPrimalityCheck() {
  if (primalityBusy) return;
  const rawNumber = document.getElementById("number-input").value.trim();
  const rawK = document.getElementById("rounds-input").value.trim();
  const useSmallPrimes = document.getElementById("small-primes-toggle").checked;

  showPrimalityError("");
  if (!rawNumber) {
    showPrimalityError("Vui lòng nhập một số nguyên để kiểm tra.");
    setPrimalityStatus("Dữ liệu nhập chưa hợp lệ", false);
    return;
  }

  const kNum = Number(rawK);
  if (!rawK || !Number.isInteger(kNum) || kNum < 1 || kNum > 200) {
    showPrimalityError("Số vòng k phải là số nguyên từ 1 đến 200.");
    setPrimalityStatus("Số vòng k không hợp lệ", false);
    return;
  }

  const button = document.getElementById("check-primality");
  primalityBusy = true;
  button.disabled = true;
  button.dataset.label ||= button.innerHTML;
  button.textContent = "Đang chạy Miller-Rabin...";
  setPrimalityStatus("Đang kiểm tra...", false);

  try {
    const response = await fetch("/api/primality", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        number: rawNumber,
        k: kNum,
        use_small_primes: useSmallPrimes,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Không thể kiểm tra số nguyên tố.");
    }
    renderPrimalityResult(data);
    setPrimalityStatus(
      data.is_probable_prime ? "Có khả năng là số nguyên tố" : "Đã phát hiện không phải số nguyên tố",
      data.is_probable_prime,
    );
  } catch (error) {
    showPrimalityError(error.message);
    setPrimalityStatus("Lỗi kiểm tra", false);
  } finally {
    primalityBusy = false;
    button.disabled = false;
    button.innerHTML = button.dataset.label;
  }
}

document.getElementById("check-primality").addEventListener("click", runPrimalityCheck);
document.querySelectorAll(".preset-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.getElementById("number-input").value = btn.dataset.sample;
    showPrimalityError("");
  });
});
