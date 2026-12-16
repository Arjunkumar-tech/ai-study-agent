
(() => {
  function initDashboardLayout() {
    const selectors = [
      "#practice-panel",
      "#profile",
      "#planner-panel",
      "#smart-notes",
      "#tutor",
      ".recent-panel"
    ];

    selectors.forEach(selector => {
      const panel = document.querySelector(selector);
      if (!panel || panel.dataset.accordionReady === "true") return;

      const heading = panel.querySelector("h2, h3");
      const title = heading?.textContent.trim() || "Study Section";

      const details = document.createElement("details");
      details.className = "dashboard-accordion";

      const summary = document.createElement("summary");
      summary.className = "dashboard-accordion-summary";

      const titleText = document.createElement("span");
      titleText.textContent = title;

      const arrow = document.createElement("span");
      arrow.className = "accordion-arrow";
      arrow.textContent = "＋";

      summary.append(titleText, arrow);
      details.appendChild(summary);

      panel.parentNode.insertBefore(details, panel);
      details.appendChild(panel);

      panel.dataset.accordionReady = "true";
    });

    // Open the correct section when a dashboard shortcut is tapped.
    document.addEventListener("click", event => {
      const link = event.target.closest('a[href^="#"]');
      if (!link) return;

      const targetId = link.getAttribute("href").slice(1);
      const target = document.getElementById(targetId);
      const section = target?.closest(".dashboard-accordion");

      if (section) section.open = true;
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initDashboardLayout);
  } else {
    initDashboardLayout();
  }
})();
