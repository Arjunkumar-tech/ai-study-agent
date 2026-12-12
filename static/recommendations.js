
(() => {
  function initRecommendations() {
    const panel = document.querySelector("#practice-panel");
    if (!panel || document.querySelector("#study-recommendations")) return;

    const hindi = () => document.documentElement.lang === "hi";

    const section = document.createElement("section");
    section.id = "study-recommendations";
    section.className = "study-recommendations";

    const title = document.createElement("h3");
    title.textContent = hindi()
      ? "मेरी Smart Study Recommendations"
      : "My Smart Study Recommendations";

    const description = document.createElement("p");
    description.className = "subtle";
    description.textContent = hindi()
      ? "आपके टेस्ट रिजल्ट के आधार पर व्यक्तिगत पढ़ाई की योजना।"
      : "A personalised study plan based on your practice results.";

    const overview = document.createElement("div");
    overview.className = "recommendation-overview";

    const advice = document.createElement("div");
    advice.className = "recommendation-advice";

    const recHeading = document.createElement("h4");
    recHeading.textContent = hindi()
      ? "आपके लिए सुझाव"
      : "Recommended Actions";

    const recList = document.createElement("div");
    recList.className = "recommendation-list";

    const planHeading = document.createElement("h4");
    planHeading.textContent = hindi()
      ? "आपकी 7-दिन की Study Plan"
      : "Your 7-Day Study Plan";

    const plan = document.createElement("div");
    plan.className = "recommendation-plan";

    const status = document.createElement("p");
    status.className = "recommendation-status";
    status.setAttribute("role", "status");

    const refresh = document.createElement("button");
    refresh.type = "button";
    refresh.textContent = hindi()
      ? "योजना Refresh करें"
      : "Refresh Study Plan";

    section.append(
      title, description, overview, advice,
      recHeading, recList, planHeading, plan, status, refresh
    );

    const insights = panel.querySelector("#practice-insights");
    if (insights) insights.before(section);
    else panel.append(section);

    function card(label, value) {
      const item = document.createElement("article");
      item.className = "recommendation-stat";

      const name = document.createElement("span");
      name.textContent = label;

      const number = document.createElement("strong");
      number.textContent = String(value);

      item.append(name, number);
      return item;
    }

    function render(data) {
      overview.replaceChildren(
        card(
          hindi() ? "रोज़ के प्रश्न" : "Daily Question Target",
          data.daily_question_target
        ),
        card(
          hindi() ? "कुल Accuracy" : "Overall Accuracy",
          `${data.progress.overall_accuracy}%`
        ),
        card(
          hindi() ? "कमजोर टॉपिक्स" : "Weak Topics",
          data.progress.weak_topics_count
        ),
        card(
          hindi() ? "ट्रैक किए टॉपिक्स" : "Topics Tracked",
          data.progress.topics_tracked
        )
      );

      advice.textContent = data.message;

      recList.replaceChildren();

      if (!data.recommendations.length) {
        const empty = document.createElement("p");
        empty.textContent = hindi()
          ? "अभी कोई नया सुझाव उपलब्ध नहीं है।"
          : "No additional recommendations right now.";
        recList.append(empty);
      }

      data.recommendations.forEach(item => {
        const article = document.createElement("article");
        article.className = "recommendation-card";

        const heading = document.createElement("strong");
        heading.textContent = item.title;

        const detail = document.createElement("p");
        detail.textContent = item.description;

        article.append(heading, detail);

        if (item.subject && item.topic) {
          const button = document.createElement("button");
          button.type = "button";
          button.textContent = hindi()
            ? "इस टॉपिक का अभ्यास करें"
            : "Practise This Topic";

          button.addEventListener("click", () => {
            const form = document.querySelector("#practice-form");
            if (!form) return;

            form.elements.subject.value = item.subject;
            form.elements.topic.value = item.topic;

            if (item.suggested_difficulty) {
              form.elements.difficulty.value =
                item.suggested_difficulty;
            }

            form.scrollIntoView({behavior: "smooth"});
            form.elements.topic.focus();
          });

          article.append(button);
        }

        recList.append(article);
      });

      plan.replaceChildren();

      data.study_plan.forEach(item => {
        const article = document.createElement("article");
        article.className = "recommendation-day";

        const heading = document.createElement("h5");
        heading.textContent = hindi()
          ? `दिन ${item.day} · ${item.title}`
          : `Day ${item.day} · ${item.title}`;

        const detail = document.createElement("p");
        detail.textContent = item.instruction;

        const target = document.createElement("span");
        target.textContent = hindi()
          ? `${item.question_target} प्रश्न · ${item.difficulty}`
          : `${item.question_target} questions · ${item.difficulty}`;

        article.append(heading, detail, target);

        if (item.focus_topics.length) {
          const topics = document.createElement("p");
          topics.className = "subtle";
          topics.textContent = item.focus_topics
            .map(topic => `${topic.subject}: ${topic.topic}`)
            .join(" · ");
          article.append(topics);
        }

        plan.append(article);
      });
    }

    async function load() {
      refresh.disabled = true;
      status.textContent = hindi()
        ? "आपकी Study Plan तैयार हो रही है…"
        : "Loading your study plan…";

      try {
        const response = await fetch(
          "/api/practice/recommendations",
          {credentials: "same-origin"}
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Could not load recommendations.");
        }

        render(data);
        status.textContent = hindi()
          ? "आपकी Study Plan अपडेट हो गई है।"
          : "Your study plan is up to date.";

      } catch (error) {
        status.textContent = error.message;
      } finally {
        refresh.disabled = false;
      }
    }

    refresh.addEventListener("click", load);
    load();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initRecommendations);
  } else {
    initRecommendations();
  }
})();
  
