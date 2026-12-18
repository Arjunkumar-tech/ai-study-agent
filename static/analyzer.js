
(() => {
  "use strict";

  const init = () => {
    const practicePanel = document.querySelector("#practice-panel");
    const insights = document.querySelector("#practice-insights");

    if (!practicePanel || !insights || document.querySelector("#ai-analyzer")) {
      return;
    }

    const hindi = () => document.documentElement.lang === "hi";
    const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";

    const el = (tag, text, className) => {
      const node = document.createElement(tag);
      if (text !== undefined && text !== null) node.textContent = String(text);
      if (className) node.className = className;
      return node;
    };

    const panel = el("section", undefined, "ai-analyzer");
    panel.id = "ai-analyzer";

    const heading = el("div", undefined, "analyzer-heading");
    heading.append(
      el("p", "PHASE 6 · LEARNING INTELLIGENCE", "eyebrow"),
      el("h3", "AI Student Performance Analyzer"),
      el(
        "p",
        "Understand your strengths, identify learning gaps and improve your exam preparation."
      )
    );

    const status = el("p", "", "analyzer-status");
    status.setAttribute("role", "status");

    const summary = el("div", undefined, "analyzer-summary");
    const level = el("div", undefined, "analyzer-level");
    const subjectSection = el("div", undefined, "analyzer-section");
    const topicSection = el("div", undefined, "analyzer-section");
    const actionSection = el("div", undefined, "analyzer-section");
    const mistakeSection = el("div", undefined, "analyzer-section");

    const refresh = el(
      "button",
      "Refresh Analysis",
      "analyzer-refresh"
    );
    refresh.type = "button";

    subjectSection.append(
      el("h4", "Subject-wise Performance"),
      el("div", undefined, "analyzer-subjects")
    );

    topicSection.append(
      el("h4", "Topic Performance"),
      el("div", undefined, "analyzer-topics")
    );

    actionSection.append(
      el("h4", "Your Improvement Action Plan"),
      el("div", undefined, "analyzer-actions")
    );

    mistakeSection.append(
      el("h4", "Recent Mistake Analysis"),
      el("div", undefined, "analyzer-mistakes")
    );

    panel.append(
      heading,
      status,
      level,
      summary,
      subjectSection,
      topicSection,
      actionSection,
      mistakeSection,
      refresh
    );

    insights.insertAdjacentElement("afterend", panel);

    function metric(label, value) {
      const card = el("article", undefined, "analyzer-stat");
      card.append(el("span", label), el("strong", value));
      return card;
    }

    function render(data) {
      const s = data.summary || {};

      summary.replaceChildren(
        metric("Tests Completed", s.tests_completed ?? 0),
        metric("Questions Attempted", s.questions_answered ?? 0),
        metric("Correct Answers", s.correct_answers ?? 0),
        metric("Overall Accuracy", `${s.overall_accuracy ?? 0}%`)
      );

      level.replaceChildren(
        el("strong", `Performance Level: ${s.performance_level || "not_started"}`),
        el("p", s.message || "Complete a practice test to begin.")
      );

      const subjectContainer = subjectSection.querySelector(".analyzer-subjects");
      subjectContainer.replaceChildren();

      if (!(data.subjects || []).length) {
        subjectContainer.append(
          el("p", "Complete your first practice test to see subject-wise performance.", "analyzer-empty")
        );
      } else {
        data.subjects.forEach(item => {
          const card = el("article", undefined, "analyzer-card");
          const top = el("div", undefined, "analyzer-card-top");
          top.append(
            el("strong", item.subject),
            el("strong", `${item.accuracy}%`)
          );

          const track = el("div", undefined, "analyzer-track");
          const fill = el("div", undefined, "analyzer-fill");
          fill.style.width = `${Math.max(0, Math.min(100, Number(item.accuracy) || 0))}%`;
          track.append(fill);

          card.append(
            top,
            track,
            el("p", `${item.correct}/${item.questions} correct · ${item.attempts} tests`)
          );
          subjectContainer.append(card);
        });
      }

      const topicContainer = topicSection.querySelector(".analyzer-topics");
      topicContainer.replaceChildren();

      if (!(data.topics || []).length) {
        topicContainer.append(
          el("p", "Your topic analysis will appear after your first test.", "analyzer-empty")
        );
      } else {
        data.topics.forEach(item => {
          const card = el("article", undefined, "analyzer-card");
          const top = el("div", undefined, "analyzer-card-top");
          const statusText = item.status === "weak"
            ? "Needs improvement"
            : item.status === "strong"
              ? "Strong"
              : "Developing";

          top.append(
            el("strong", `${item.subject} · ${item.topic}`),
            el("span", `${item.accuracy}%`)
          );

          const track = el("div", undefined, "analyzer-track");
          const fill = el("div", undefined, "analyzer-fill");
          fill.style.width = `${Math.max(0, Math.min(100, Number(item.accuracy) || 0))}%`;
          track.append(fill);

          card.append(
            top,
            track,
            el("p", `${statusText} · ${item.questions} questions · ${item.correct} correct`)
          );

          if (item.status === "weak") {
            const button = el("button", "Practise This Topic");
            button.type = "button";
            button.addEventListener("click", () => {
              const form = document.querySelector("#practice-form");
              if (!form) return;
              form.elements.subject.value = item.subject;
              form.elements.topic.value = item.topic;
              form.elements.difficulty.value = "easy";
              form.scrollIntoView({ behavior: "smooth", block: "start" });
            });
            card.append(button);
          }

          topicContainer.append(card);
        });
      }

      const actionContainer = actionSection.querySelector(".analyzer-actions");
      actionContainer.replaceChildren();

      if (!(data.action_plan || []).length) {
        actionContainer.append(
          el("p", "Keep practising to receive improvement recommendations.", "analyzer-empty")
        );
      } else {
        data.action_plan.forEach(item => {
          const card = el("article", undefined, "analyzer-action-card");
          card.append(
            el("strong", item.title),
            el("p", item.description)
          );

          if (item.topic && item.subject) {
            const button = el("button", "Practise Now");
            button.type = "button";
            button.addEventListener("click", () => {
              const form = document.querySelector("#practice-form");
              if (!form) return;
              form.elements.subject.value = item.subject;
              form.elements.topic.value = item.topic;
              form.elements.difficulty.value = "easy";
              form.scrollIntoView({ behavior: "smooth", block: "start" });
            });
            card.append(button);
          }

          actionContainer.append(card);
        });
      }

      const mistakeContainer = mistakeSection.querySelector(".analyzer-mistakes");
      mistakeContainer.replaceChildren();

      const mistakes = data.mistake_analysis?.recent_mistakes || [];

      if (!mistakes.length) {
        mistakeContainer.append(
          el("p", "No mistakes to review yet. Keep practising!", "analyzer-empty")
        );
      } else {
        mistakes.forEach((item, index) => {
          const card = el("article", undefined, "analyzer-mistake-card");
          card.append(
            el("strong", `${index + 1}. ${item.subject} · ${item.topic}`),
            el("p", item.question),
            el("p", `Your answer: ${item.your_answer || "Not answered"}`),
            el("p", `Correct answer: ${item.correct_answer || "Not available"}`),
            el("p", item.explanation || "Review this question again.")
          );
          mistakeContainer.append(card);
        });
      }

      status.textContent = "Performance analysis updated.";
    }

    async function loadAnalyzer() {
      refresh.disabled = true;
      status.textContent = "Analysing your performance…";

      try {
        const response = await fetch("/api/practice/analyzer", {
          method: "GET",
          credentials: "same-origin",
          headers: { "Accept": "application/json" }
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
          throw new Error(data.error || "Unable to load performance analysis.");
        }

        render(data);
      } catch (error) {
        status.textContent = error.message;
      } finally {
        refresh.disabled = false;
      }
    }

    refresh.addEventListener("click", loadAnalyzer);
    loadAnalyzer();

    // Refresh analysis after a student submits a practice test.
    document.addEventListener("click", event => {
      if (
        event.target.closest("#practice-quiz button") ||
        event.target.closest("#practice-result button")
      ) {
        window.setTimeout(loadAnalyzer, 1800);
      }
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
                             
