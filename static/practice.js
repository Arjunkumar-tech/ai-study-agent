
(() => {
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";
  const hindi = () => document.documentElement.lang === "hi";

  async function request(url, method = "GET", data = null) {
    const headers = {"Content-Type": "application/json"};

    if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
      headers["X-CSRFToken"] = csrf;
    }

    const options = {
      method,
      headers,
      credentials: "same-origin"
    };

    if (data !== null) options.body = JSON.stringify(data);

    const response = await fetch(url, options);
    const result = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(result.error || "Request failed");
    }

    return result;
  }

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function init() {
    const profile = document.querySelector("#profile");
    if (!profile || document.querySelector("#practice-panel")) return;

    const cards = document.querySelectorAll(".tool-card");

    cards.forEach(card => {
      const heading = card.querySelector("h3");

      if (heading && heading.textContent.trim().toLowerCase() === "practice tests") {
        card.classList.remove("tool-muted");
        card.classList.add("tool-primary");

        const tag = card.querySelector(".tool-tag");
        if (tag) tag.textContent = "AVAILABLE NOW";

        const description = card.querySelector("p:not(.tool-tag)");
        if (description) {
          description.textContent =
            "Create MCQ tests, check your score and improve your preparation.";
        }

        const old = card.querySelector(".muted-label");
        if (old) {
          const link = element("a", "Start practice", "button");
          link.href = "#practice-panel";
          old.replaceWith(link);
        }
      }
    });

    const panel = element("section", undefined, "panel practice-panel");
    panel.id = "practice-panel";

    const heading = element("div", undefined, "panel-heading");
    const headingText = element("div");

    headingText.append(
      element("p", "AI EXAM PREPARATION", "eyebrow"),
      element("h2", "AI Practice Test"),
      element("p", "Generate topic-wise MCQs and evaluate your preparation.")
    );

    heading.append(headingText, element("span", "◎", "heading-icon"));

    const form = element("form", undefined, "practice-form");
    form.id = "practice-form";

    function field(labelText, name, type, options) {
      const label = element("label", labelText);
      let input;

      if (type === "select") {
        input = element("select");

        options.forEach(([value, text]) => {
          const option = element("option", text);
          option.value = value;
          input.appendChild(option);
        });
      } else {
        input = element("input");
        input.type = type;
        input.maxLength = name === "topic" ? 180 : 100;
        input.placeholder = name === "subject"
          ? "e.g. Mathematics"
          : "e.g. Quadratic Equations";
        input.required = true;
      }

      input.name = name;
      if (type === "select") input.required = true;

      label.appendChild(input);
      return label;
    }

    form.append(
      field("Subject", "subject", "text"),
      field("Chapter / Topic", "topic", "text"),
      field("Difficulty", "difficulty", "select", [
        ["easy", "Easy"],
        ["medium", "Medium"],
        ["hard", "Hard"],
        ["mixed", "Mixed"]
      ]),
      field("Language", "language", "select", [
        ["en", "English"],
        ["hi", "हिन्दी"]
      ]),
      field("Number of questions", "count", "select", [
        ["5", "5 Questions"],
        ["10", "10 Questions"],
        ["15", "15 Questions"],
        ["20", "20 Questions"]
      ])
    );

    const generate = element("button", "Generate Practice Test");
    generate.type = "submit";
    form.appendChild(generate);

    const status = element("p", "", "practice-status");
    status.id = "practice-status";
    status.setAttribute("role", "status");

    const quiz = element("div");
    quiz.id = "practice-quiz";

    const result = element("div");
    result.id = "practice-result";
    result.className = "practice-result practice-hidden";

    // Performance Insights section
    const insights = element("section", undefined, "practice-insights");
    insights.id = "practice-insights";

    const insightsHeading = element("div", undefined, "insights-heading");
    insightsHeading.append(
      element(
        "h3",
        hindi() ? "मेरी पढ़ाई की Performance" : "My Performance Insights"
      ),
      element(
        "p",
        hindi()
          ? "अपनी तैयारी और कमजोर विषयों को पहचानें।"
          : "Understand your progress and identify topics that need more practice."
      )
    );

    const summary = element("div", undefined, "insights-summary");
    summary.id = "insights-summary";

    const topicHeading = element(
      "h4",
      hindi() ? "विषय के अनुसार प्रदर्शन" : "Topic-wise Performance"
    );

    const topics = element("div", undefined, "insights-topics");
    topics.id = "insights-topics";

    const weakHeading = element(
      "h4",
      hindi() ? "कमजोर विषय" : "Topics to Improve"
    );

    const weakTopics = element("div", undefined, "insights-weak");
    weakTopics.id = "insights-weak";

    const revisionHeading = element(
      "h4",
      hindi() ? "गलत प्रश्नों का Revision" : "Revise Your Mistakes"
    );

    const revisions = element("div", undefined, "insights-revisions");
    revisions.id = "insights-revisions";

    const refresh = element(
      "button",
      hindi() ? "Performance Refresh करें" : "Refresh Performance",
      "insights-refresh"
    );
    refresh.type = "button";

    insights.append(
      insightsHeading,
      summary,
      topicHeading,
      topics,
      weakHeading,
      weakTopics,
      revisionHeading,
      revisions,
      refresh
    );

    const historyHeading = element(
      "h3",
      hindi() ? "मेरी Practice History" : "My Practice History"
    );
    historyHeading.style.marginTop = "28px";

    const history = element("div");
    history.id = "practice-history";
    history.className = "recent-list";

    panel.append(
      heading,
      form,
      status,
      quiz,
      result,
      insights,
      historyHeading,
      history
    );

    profile.parentNode.insertBefore(panel, profile);

    let activeTest = null;
    let submitting = false;

    function renderQuiz(test) {
      activeTest = test;
      quiz.replaceChildren();
      result.classList.add("practice-hidden");

      const title = element("h3", test.title);
      quiz.appendChild(title);

      test.questions.forEach((question, index) => {
        const card = element("article", undefined, "practice-question");

        card.appendChild(
          element("h4", `${index + 1}. ${question.question}`)
        );

        ["A", "B", "C", "D"].forEach(key => {
          const label = element("label", undefined, "practice-option");
          const radio = element("input");

          radio.type = "radio";
          radio.name = `question-${index}`;
          radio.value = key;
          radio.required = true;

          label.append(
            radio,
            element("span", `${key}. ${question.options[key]}`)
          );

          card.appendChild(label);
        });

        quiz.appendChild(card);
      });

      const submit = element("button", "Submit Test");
      submit.type = "button";
      submit.addEventListener("click", submitTest);
      quiz.appendChild(submit);

      quiz.scrollIntoView({behavior: "smooth", block: "start"});
    }

    async function submitTest() {
      if (!activeTest || submitting) return;

      const answers = {};
      let unanswered = 0;

      activeTest.questions.forEach((question, index) => {
        const selected = quiz.querySelector(
          `input[name="question-${index}"]:checked`
        );

        if (selected) answers[String(index)] = selected.value;
        else unanswered++;
      });

      if (unanswered) {
        status.textContent = hindi()
          ? `${unanswered} प्रश्नों के उत्तर बाकी हैं।`
          : `${unanswered} question(s) are unanswered.`;
        return;
      }

      submitting = true;

      const button = quiz.querySelector("button");
      button.disabled = true;

      status.textContent = hindi()
        ? "जवाब जाँचे जा रहे हैं…"
        : "Evaluating your answers…";

      try {
        const data = await request(
          `/api/practice/tests/${activeTest.id}/submit`,
          "POST",
          {answers}
        );

        renderResult(data.result);
        await loadHistory();
        await loadInsights();

      } catch (error) {
        status.textContent = error.message;
        button.disabled = false;
      } finally {
        submitting = false;
      }
    }

    function renderResult(data) {
      quiz.replaceChildren();
      result.replaceChildren();
      result.classList.remove("practice-hidden");

      result.appendChild(
        element(
          "h3",
          hindi() ? "आपका टेस्ट रिजल्ट" : "Your Test Result"
        )
      );

      result.appendChild(
        element(
          "h2",
          `${data.score} / ${data.total_questions}  ·  ${data.percentage}%`
        )
      );

      result.appendChild(element("p", data.suggestion));

      data.feedback.forEach((item, index) => {
        const card = element("article", undefined, "practice-feedback");

        card.appendChild(
          element("strong", `${index + 1}. ${item.question}`)
        );

        card.appendChild(
          element(
            "p",
            `${hindi() ? "आपका उत्तर" : "Your answer"}: ${item.selected_answer || "—"}`
          )
        );

        card.appendChild(
          element(
            "p",
            `${hindi() ? "सही उत्तर" : "Correct answer"}: ${item.correct_answer}`
          )
        );

        card.appendChild(
          element(
            "p",
            `${item.is_correct ? "✓ " : "✗ "}${item.explanation}`
          )
        );

        result.appendChild(card);
      });

      const again = element(
        "button",
        hindi() ? "नया टेस्ट बनाएँ" : "Create Another Test"
      );

      again.type = "button";

      again.addEventListener("click", () => {
        result.classList.add("practice-hidden");
        status.textContent = "";
        form.scrollIntoView({behavior: "smooth"});
      });

      result.appendChild(again);
      result.scrollIntoView({behavior: "smooth", block: "start"});
      activeTest = null;
    }

    function renderSummary(data) {
      summary.replaceChildren();

      const items = [
        {
          label: hindi() ? "पूरे किए टेस्ट" : "Tests Completed",
          value: data.tests_completed
        },
        {
          label: hindi() ? "हल किए प्रश्न" : "Questions Answered",
          value: data.questions_answered
        },
        {
          label: hindi() ? "सही उत्तर" : "Correct Answers",
          value: data.correct_answers
        },
        {
          label: hindi() ? "कुल Accuracy" : "Overall Accuracy",
          value: `${data.overall_accuracy}%`
        }
      ];

      items.forEach(item => {
        const card = element("article", undefined, "insight-stat");
        card.append(
          element("span", item.label),
          element("strong", String(item.value))
        );
        summary.appendChild(card);
      });
    }

    function renderTopics(items) {
      topics.replaceChildren();

      if (!items.length) {
        topics.appendChild(
          element(
            "p",
            hindi()
              ? "अभी कोई Performance डेटा उपलब्ध नहीं है।"
              : "No topic performance data available yet.",
            "subtle"
          )
        );
        return;
      }

      items.forEach(item => {
        const card = element("article", undefined, "insight-topic");

        const top = element("div", undefined, "insight-topic-top");
        top.append(
          element("strong", `${item.subject} · ${item.topic}`),
          element("span", `${item.accuracy}%`)
        );

        const track = element("div", undefined, "insight-track");
        const fill = element("div", undefined, "insight-fill");
        fill.style.width = `${Math.max(0, Math.min(100, item.accuracy))}%`;
        track.appendChild(fill);

        const details = element(
          "p",
          `${hindi() ? "प्रश्न" : "Questions"}: ${item.questions_answered} · ` +
          `${hindi() ? "सही" : "Correct"}: ${item.correct_answers} · ` +
          `${hindi() ? "टेस्ट" : "Tests"}: ${item.attempts}`,
          "subtle"
        );

        card.append(top, track, details);
        topics.appendChild(card);
      });
    }

    function renderWeakTopics(items) {
      weakTopics.replaceChildren();

      if (!items.length) {
        weakTopics.appendChild(
          element(
            "p",
            hindi()
              ? "अभी कोई कमजोर विषय नहीं मिला। अभ्यास जारी रखें!"
              : "No weak topics identified yet. Keep practising!",
            "insight-empty"
          )
        );
        return;
      }

      items.forEach(item => {
        const card = element("article", undefined, "insight-weak-card");

        const details = element("div");
        details.append(
          element("strong", `${item.subject} · ${item.topic}`),
          element(
            "p",
            `${item.accuracy}% ${hindi() ? "Accuracy" : "Accuracy"} · ` +
            `${item.questions_answered} ${hindi() ? "प्रश्न" : "questions"}`,
            "subtle"
          )
        );

        const button = element(
          "button",
          hindi() ? "फिर अभ्यास करें" : "Practise Again"
        );
        button.type = "button";

        button.addEventListener("click", () => {
          form.elements.subject.value = item.subject;
          form.elements.topic.value = item.topic;
          form.scrollIntoView({behavior: "smooth", block: "start"});
          form.elements.topic.focus();
        });

        card.append(details, button);
        weakTopics.appendChild(card);
      });
    }

    function renderRevisions(items) {
      revisions.replaceChildren();

      if (!items.length) {
        revisions.appendChild(
          element(
            "p",
            hindi()
              ? "अभी Revision के लिए गलत प्रश्न उपलब्ध नहीं हैं।"
              : "No incorrect answers to revise yet.",
            "insight-empty"
          )
        );
        return;
      }

      items.forEach((item, index) => {
        const card = element("article", undefined, "insight-revision-card");

        card.append(
          element("strong", `${index + 1}. ${item.subject} · ${item.topic}`),
          element("p", item.question),
          element(
            "p",
            `${hindi() ? "सही उत्तर" : "Correct Answer"}: ${item.correct_answer}`
          ),
          element("p", item.explanation, "subtle")
        );

        revisions.appendChild(card);
      });
    }

    async function loadInsights() {
      summary.replaceChildren(
        element(
          "p",
          hindi() ? "Performance लोड हो रही है…" : "Loading performance…",
          "subtle"
        )
      );

      try {
        const data = await request("/api/practice/insights");

        renderSummary(data.summary);
        renderTopics(data.topics || []);
        renderWeakTopics(data.weak_topics || []);
        renderRevisions(data.revision_items || []);

      } catch (error) {
        summary.replaceChildren(
          element("p", error.message, "subtle")
        );
      }
    }

    async function loadHistory() {
      history.replaceChildren();

      try {
        const data = await request("/api/practice/attempts");

        if (!data.attempts.length) {
          history.appendChild(
            element(
              "p",
              hindi() ? "अभी कोई टेस्ट पूरा नहीं हुआ है।" : "No completed practice tests yet.",
              "subtle"
            )
          );
          return;
        }

        data.attempts.forEach(item => {
          const row = element("article", undefined, "practice-history-item");

          row.append(
            element("strong", item.title),
            element(
              "p",
              `Score: ${item.score}/${item.total_questions} · ${item.percentage}%`
            ),
            element("p", item.submitted_at || "")
          );

          history.appendChild(row);
        });

      } catch (error) {
        history.appendChild(element("p", error.message, "subtle"));
      }
    }

    refresh.addEventListener("click", loadInsights);

    form.addEventListener("submit", async event => {
      event.preventDefault();

      const data = Object.fromEntries(new FormData(form).entries());
      data.count = Number(data.count);

      generate.disabled = true;

      status.textContent = hindi()
        ? "आपका टेस्ट तैयार हो रहा है…"
        : "Generating your practice test…";

      quiz.replaceChildren();
      result.classList.add("practice-hidden");

      try {
        const response = await request(
          "/api/practice/generate",
          "POST",
          data
        );

        renderQuiz(response.test);

        status.textContent = hindi()
          ? "टेस्ट तैयार है। सभी प्रश्नों के उत्तर दें।"
          : "Your test is ready. Answer all questions.";

      } catch (error) {
        status.textContent = error.message;
      } finally {
        generate.disabled = false;
      }
    });

    loadHistory();
    loadInsights();
  }
    const recommendationScript = document.createElement("script");
    recommendationScript.src = "/static/recommendations.js";
    recommendationScript.defer = true;
    document.body.appendChild(recommendationScript);
  
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
                       
