document.addEventListener("DOMContentLoaded", () => {
  const fileInput = document.getElementById("file");
  const fileInfo = document.getElementById("file-info");
  const form = document.getElementById("upload-form");
  const MAX_MB = 20;

  if (fileInput) {
    fileInput.addEventListener("change", () => {
      const f = fileInput.files[0];
      if (!f) { fileInfo.textContent = ""; return; }
      const mb = (f.size / 1024 / 1024).toFixed(2);
      fileInfo.textContent = `${f.name} (${mb} MB)`;
      fileInfo.className = f.size > MAX_MB * 1024 * 1024 ? "file-info error" : "file-info ok";
    });
  }

  if (form) {
    form.addEventListener("submit", e => {
      const f = fileInput && fileInput.files[0];
      if (!f) return;

      if (!f.name.toLowerCase().endsWith(".pdf")) {
        e.preventDefault();
        showError("Nur PDF-Dateien sind erlaubt.");
        return;
      }
      if (f.size > MAX_MB * 1024 * 1024) {
        e.preventDefault();
        showError(`Die Datei überschreitet das Limit von ${MAX_MB} MB.`);
      }
    });
  }

  function showError(msg) {
    let list = document.querySelector(".error-list");
    if (!list) {
      list = document.createElement("ul");
      list.className = "error-list";
      form.insertAdjacentElement("beforebegin", list);
    }
    list.innerHTML = `<li>${msg}</li>`;
  }
});
