// Local testing tools (templates/_dev_tools.html). The toggle shows or hides
// every .dev-only element and is remembered in this browser.
(() => {
  const KEY = "laqueta.devTools";
  const toggle = document.getElementById("dev-toggle");
  const show = (on) => {
    document.documentElement.classList.toggle("dev-on", on);
    toggle.setAttribute("aria-pressed", String(on));
  };
  show(window.localStorage.getItem(KEY) === "1");
  toggle.addEventListener("click", () => {
    const on = !document.documentElement.classList.contains("dev-on");
    window.localStorage.setItem(KEY, on ? "1" : "0");
    show(on);
  });

  document.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-dev-lesson]");
    if (!button) return;
    event.preventDefault();
    button.disabled = true;
    const { response, body } = await window.LaQueta.api(
      `/dev/lessons/${encodeURIComponent(button.dataset.devLesson)}/stars`,
      { method: "POST", body: JSON.stringify({ stars: Number(button.dataset.devStars) }) },
    );
    if (response.ok) {
      window.location.reload();
    } else {
      button.disabled = false;
      button.title = body.error || "Could not change the lesson";
    }
  });
})();
