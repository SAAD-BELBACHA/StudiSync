document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("search-form");
  if (!form) return;

  form.querySelectorAll("[data-filter]").forEach(el => {
    el.addEventListener("change", () => form.submit());
  });
});
