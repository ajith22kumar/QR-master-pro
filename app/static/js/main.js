// app/static/js/main.js
// Dark/light mode toggle. State is kept in-memory + the data-bs-theme attribute;
// (no localStorage is used here intentionally to keep this snippet portable -
// feel free to add localStorage.getItem/setItem if running this outside of
// an environment where it's restricted.)

document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("themeToggle");
  const html = document.documentElement;
  const icon = toggleBtn ? toggleBtn.querySelector("i") : null;

  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  if (prefersDark) {
    html.setAttribute("data-bs-theme", "dark");
    if (icon) icon.className = "fa-solid fa-sun";
  }

  if (toggleBtn) {
    toggleBtn.addEventListener("click", () => {
      const isDark = html.getAttribute("data-bs-theme") === "dark";
      html.setAttribute("data-bs-theme", isDark ? "light" : "dark");
      if (icon) icon.className = isDark ? "fa-solid fa-moon" : "fa-solid fa-sun";
    });
  }
});
