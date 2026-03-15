document.addEventListener("DOMContentLoaded", async () => {
  const btn = document.getElementById("upvote-btn");
  if (!btn) return;

  const docId = btn.dataset.docId;
  const countEl = document.getElementById("upvote-count");
  const msgEl = document.getElementById("vote-msg");
  const VOTED_KEY = `studisync_voted_${docId}`;
  const TOKEN_KEY = "studisync_vote_token";

  // Mark already-voted state immediately from localStorage
  if (localStorage.getItem(VOTED_KEY)) {
    markVoted();
  }

  btn.addEventListener("click", async () => {
    if (btn.disabled) return;

    if (localStorage.getItem(VOTED_KEY)) {
      showMsg("Du hast bereits abgestimmt.");
      return;
    }

    btn.disabled = true;

    try {
      const tokenHash = await getTokenHash(docId);
      const res = await fetch(`/doc/${docId}/upvote`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token_hash: tokenHash }),
      });

      if (!res.ok) throw new Error("Server error");
      const data = await res.json();
      countEl.textContent = data.upvotes;

      if (data.already_voted) {
        showMsg("Du hast bereits abgestimmt.");
        markVoted();
      } else {
        localStorage.setItem(VOTED_KEY, "1");
        markVoted();
        showMsg("Danke für dein Feedback!");
      }
    } catch {
      btn.disabled = false;
      showMsg("Abstimmung fehlgeschlagen. Bitte erneut versuchen.");
    }
  });

  async function getTokenHash(documentId) {
    let token = localStorage.getItem(TOKEN_KEY);
    if (!token) {
      token = generateUUID();
      localStorage.setItem(TOKEN_KEY, token);
    }
    const msgBuffer = new TextEncoder().encode(token + documentId);
    const hashBuffer = await crypto.subtle.digest("SHA-256", msgBuffer);
    return Array.from(new Uint8Array(hashBuffer))
      .map(b => b.toString(16).padStart(2, "0"))
      .join("");
  }

  function generateUUID() {
    if (crypto.randomUUID) return crypto.randomUUID();
    // Fallback for plain HTTP dev
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, c => {
      const r = Math.random() * 16 | 0;
      return (c === "x" ? r : (r & 0x3 | 0x8)).toString(16);
    });
  }

  function markVoted() {
    btn.disabled = true;
    btn.classList.add("voted");
    btn.title = "Bereits abgestimmt";
  }

  function showMsg(text) {
    msgEl.textContent = text;
    setTimeout(() => { msgEl.textContent = ""; }, 3000);
  }
});
