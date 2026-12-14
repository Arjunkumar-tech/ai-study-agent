
(() => {
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";
  const $ = (selector, root = document) => root.querySelector(selector);
  const hindi = () => document.documentElement.lang === "hi";

  const text = (en, hi) => hindi() ? hi : en;

  async function api(url, method = "GET", data = null) {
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

  function el(tag, value = "", className = "") {
    const node = document.createElement(tag);
    node.textContent = value;
    if (className) node.className = className;
    return node;
  }

  function init() {
    const profile = $("#profile");
    if (!profile || $("#planner-panel")) return;

    const panel = el("section", "", "panel planner-panel");
    panel.id = "planner-panel";

    const heading = el("div", "", "panel-heading");
    const headingText = el("div");

    headingText.append(
      el("p", "PERSONALISED STUDY ROUTINE", "eyebrow"),
      el("h2", text("My AI Study Planner", "मेरा AI स्टडी प्लानर")),
      el("p", text(
        "Plan your study day, track goals and build consistent habits.",
        "अपनी पढ़ाई की योजना बनाएँ, लक्ष्य पूरे करें और नियमित पढ़ाई की आदत बनाएँ।"
      ))
    );

    heading.append(headingText, el("span", "◷", "heading-icon"));

    // Overview
    const overview = el("div", "", "planner-overview");
    overview.id = "planner-overview";

    // Goal settings
    const goalSection = el("div", "", "planner-section");
    goalSection.append(
      el("h3", text("Study Goals", "पढ़ाई के लक्ष्य")),
      el("p", text(
        "Set your daily study time and weekly study days.",
        "रोज़ाना पढ़ाई का समय और साप्ताहिक लक्ष्य तय करें।"
      ))
    );

    const goalForm = el("form", "", "planner-goal-form");
    goalForm.id = "planner-goal-form";

    const dailyLabel = el("label", text(
      "Daily study target (minutes)",
      "रोज़ाना पढ़ाई का लक्ष्य (मिनट)"
    ));
    const dailyInput = el("input");
    dailyInput.type = "number";
    dailyInput.name = "daily_target_minutes";
    dailyInput.min = "15";
    dailyInput.max = "600";
    dailyInput.required = true;
    dailyLabel.appendChild(dailyInput);

    const weeklyLabel = el("label", text(
      "Weekly target (days)",
      "साप्ताहिक लक्ष्य (दिन)"
    ));
    const weeklyInput = el("input");
    weeklyInput.type = "number";
    weeklyInput.name = "weekly_target_days";
    weeklyInput.min = "1";
    weeklyInput.max = "7";
    weeklyInput.required = true;
    weeklyLabel.appendChild(weeklyInput);

    const saveGoal = el("button", text("Save Goals", "लक्ष्य सेव करें"));
    saveGoal.type = "submit";

    goalForm.append(dailyLabel, weeklyLabel, saveGoal);

    const goalStatus = el("p", "", "planner-status");
    goalStatus.id = "planner-goal-status";

    goalSection.append(goalForm, goalStatus);

    // Create task
    const taskSection = el("div", "", "planner-section");
    taskSection.append(
      el("h3", text("Create Study Task", "पढ़ाई का नया टास्क")),
      el("p", text(
        "Add a chapter, revision session or practice activity.",
        "अध्याय, रिवीजन या अभ्यास का टास्क जोड़ें।"
      ))
    );

    const taskForm = el("form", "", "planner-task-form");
    taskForm.id = "planner-task-form";

    function field(labelText, name, type, placeholder = "") {
      const label = el("label", labelText);
      const input = el("input");
      input.name = name;
      input.type = type;
      input.required = ["title", "subject", "task_date", "duration_minutes"].includes(name);
      input.placeholder = placeholder;

      if (name === "title") input.maxLength = 160;
      if (name === "subject") input.maxLength = 100;
      if (name === "topic") input.maxLength = 180;
      if (name === "duration_minutes") {
        input.min = "5";
        input.max = "600";
        input.value = "30";
      }

      label.appendChild(input);
      return label;
    }

    taskForm.append(
      field(text("Task title", "टास्क का नाम"), "title", "text",
        text("e.g. Revise Chapter 1", "जैसे अध्याय 1 का रिवीजन")),
      field(text("Subject", "विषय"), "subject", "text",
        text("e.g. Mathematics", "जैसे गणित")),
      field(text("Topic / Chapter (optional)", "टॉपिक / अध्याय (वैकल्पिक)"),
        "topic", "text", text("Chapter name", "अध्याय का नाम")),
      field(text("Study date", "पढ़ाई की तारीख"), "task_date", "date"),
      field(text("Duration (minutes)", "समय (मिनट)"),
        "duration_minutes", "number")
    );

    const difficultyLabel = el("label", text("Difficulty", "कठिनाई स्तर"));
    const difficulty = el("select");
    difficulty.name = "difficulty";

    [
      ["easy", text("Easy", "आसान")],
      ["medium", text("Medium", "मध्यम")],
      ["hard", text("Hard", "कठिन")]
    ].forEach(([value, label]) => {
      const option = el("option", label);
      option.value = value;
      difficulty.appendChild(option);
    });

    difficultyLabel.appendChild(difficulty);

    const addTask = el("button", text("Add Study Task", "टास्क जोड़ें"));
    addTask.type = "submit";

    taskForm.append(difficultyLabel, addTask);

    const taskStatus = el("p", "", "planner-status");
    taskStatus.id = "planner-task-status";

    taskSection.append(taskForm, taskStatus);

    // Task list
    const listSection = el("div", "", "planner-section");
    const listHeading = el("div", "", "planner-list-heading");

    listHeading.append(
      el("h3", text("My Daily Timetable", "मेरा दैनिक टाइमटेबल"))
    );

    const dateFilter = el("input");
    dateFilter.type = "date";
    dateFilter.id = "planner-date-filter";
    dateFilter.setAttribute("aria-label", text("Select study date", "तारीख चुनें"));

    listHeading.appendChild(dateFilter);

    const taskList = el("div", "", "planner-task-list");
    taskList.id = "planner-task-list";

    listSection.append(listHeading, taskList);

    // Weekly progress
    const weeklySection = el("div", "", "planner-section");
    weeklySection.append(
      el("h3", text("Weekly Progress", "साप्ताहिक प्रगति"))
    );

    const weeklyProgress = el("div", "", "planner-weekly-progress");
    weeklyProgress.id = "planner-weekly-progress";

    weeklySection.appendChild(weeklyProgress);

    panel.append(
      heading,
      overview,
      goalSection,
      taskSection,
      listSection,
      weeklySection
    );

    profile.insertAdjacentElement("afterend", panel);

    let currentOverview = null;

    function renderOverview(data) {
      currentOverview = data;

      const today = data.today;
      const week = data.week;

      overview.replaceChildren();

      const stats = [
        [
          text("Study Streak", "स्टडी स्ट्रीक"),
          `${data.streak_days} ${text("days", "दिन")}`
        ],
        [
          text("Today's Tasks", "आज के टास्क"),
          `${today.completed_tasks}/${today.total_tasks}`
        ],
        [
          text("Study Time", "पढ़ाई का समय"),
          `${today.completed_minutes}/${today.target_minutes} ${text("min", "मिनट")}`
        ],
        [
          text("Weekly Progress", "साप्ताहिक प्रगति"),
          `${week.completed_days}/${week.target_days} ${text("days", "दिन")}`
        ]
      ];

      stats.forEach(([label, value]) => {
        const card = el("div", "", "planner-stat");
        card.append(el("span", label), el("strong", value));
        overview.appendChild(card);
      });

      const targetMessage = el(
        "p",
        today.target_reached
          ? text("Daily study goal achieved! Great work.", "आज का पढ़ाई लक्ष्य पूरा हुआ! शानदार काम।")
          : text("Keep going. Complete your daily study target.", "जारी रखें। अपना दैनिक पढ़ाई लक्ष्य पूरा करें।"),
        "planner-goal-message"
      );

      overview.appendChild(targetMessage);

      weeklyProgress.replaceChildren();

      const percent = week.target_days
        ? Math.min(100, Math.round(week.completed_days / week.target_days * 100))
        : 0;

      const weeklyText = el(
        "p",
        `${text("Completed study days", "पूरे किए गए पढ़ाई के दिन")}: ${week.completed_days} / ${week.target_days}`
      );

      const track = el("div", "", "planner-progress-track");
      const fill = el("div", "", "planner-progress-fill");
      fill.style.width = `${percent}%`;
      track.appendChild(fill);

      const minutes = el(
        "p",
        `${text("Completed study time this week", "इस सप्ताह पूरा पढ़ाई समय")}: ${week.completed_minutes} ${text("minutes", "मिनट")}`
      );

      weeklyProgress.append(weeklyText, track, minutes);
    }

    function renderTasks(tasks) {
      taskList.replaceChildren();

      if (!tasks.length) {
        taskList.appendChild(
          el("p", text(
            "No tasks for this date. Add your first study task above.",
            "इस तारीख के लिए कोई टास्क नहीं है। ऊपर अपना पहला टास्क जोड़ें।"
          ), "planner-empty")
        );
        return;
      }

      tasks.forEach(task => {
        const card = el("article", "", "planner-task-card");
        if (task.completed) card.classList.add("is-completed");

        const main = el("div", "", "planner-task-main");

        const checkbox = el("input");
        checkbox.type = "checkbox";
        checkbox.checked = task.completed;
        checkbox.setAttribute(
          "aria-label",
          text("Mark task complete", "टास्क पूरा चिह्नित करें")
        );

        checkbox.addEventListener("change", async () => {
          checkbox.disabled = true;
          try {
            await api(`/api/planner/tasks/${task.id}`, "PATCH", {
              completed: checkbox.checked
            });
            await refresh();
          } catch (error) {
            checkbox.checked = !checkbox.checked;
            taskStatus.textContent = error.message;
            checkbox.disabled = false;
          }
        });

        const details = el("div", "", "planner-task-details");
        details.append(
          el("strong", task.title),
          el("p", `${task.subject}${task.topic ? " · " + task.topic : ""}`),
          el("span",
            `${task.duration_minutes} ${text("min", "मिनट")} · ${task.difficulty}`)
        );

        main.append(checkbox, details);

        const actions = el("div", "", "planner-task-actions");
        const status = el(
          "span",
          task.completed
            ? text("Completed", "पूरा हुआ")
            : text("Pending", "बाकी है"),
          "planner-task-state"
        );

        const remove = el("button", text("Delete", "हटाएँ"), "planner-delete");
        remove.type = "button";

        remove.addEventListener("click", async () => {
          if (!confirm(text("Delete this study task?", "क्या यह टास्क हटाना चाहते हैं?"))) return;

          remove.disabled = true;

          try {
            await api(`/api/planner/tasks/${task.id}`, "DELETE");
            await refresh();
          } catch (error) {
            taskStatus.textContent = error.message;
            remove.disabled = false;
          }
        });

        actions.append(status, remove);
        card.append(main, actions);
        taskList.appendChild(card);
      });
    }

    async function refresh() {
      taskList.textContent = text("Loading tasks…", "टास्क लोड हो रहे हैं…");

      try {
        const date = dateFilter.value;
        const [overviewData, taskData, goalData] = await Promise.all([
          api("/api/planner/overview"),
          api(`/api/planner/tasks?date=${encodeURIComponent(date || "")}`),
          api("/api/planner/goals")
        ]);

        if (!dateFilter.value) {
          dateFilter.value = overviewData.date;
        }

        renderOverview(overviewData);
        renderTasks(taskData.tasks || []);

        dailyInput.value = goalData.goal.daily_target_minutes;
        weeklyInput.value = goalData.goal.weekly_target_days;

      } catch (error) {
        taskList.textContent = error.message;
      }
    }

    goalForm.addEventListener("submit", async event => {
      event.preventDefault();
      saveGoal.disabled = true;
      goalStatus.textContent = text("Saving goals…", "लक्ष्य सेव हो रहे हैं…");

      try {
        await api("/api/planner/goals", "PUT", {
          daily_target_minutes: Number(dailyInput.value),
          weekly_target_days: Number(weeklyInput.value)
        });

        goalStatus.textContent = text("Study goals saved.", "पढ़ाई के लक्ष्य सेव हो गए।");
        await refresh();

      } catch (error) {
        goalStatus.textContent = error.message;
      } finally {
        saveGoal.disabled = false;
      }
    });

    taskForm.addEventListener("submit", async event => {
      event.preventDefault();
      addTask.disabled = true;
      taskStatus.textContent = text("Adding study task…", "स्टडी टास्क जोड़ा जा रहा है…");

      const data = Object.fromEntries(new FormData(taskForm).entries());
      data.duration_minutes = Number(data.duration_minutes);

      try {
        await api("/api/planner/tasks", "POST", data);
        taskStatus.textContent = text("Study task added.", "स्टडी टास्क जुड़ गया।");

        const selectedDate = data.task_date;
        taskForm.reset();
        taskForm.elements.duration_minutes.value = "30";
        taskForm.elements.task_date.value = selectedDate;

        dateFilter.value = selectedDate;
        await refresh();

      } catch (error) {
        taskStatus.textContent = error.message;
      } finally {
        addTask.disabled = false;
      }
    });

    dateFilter.addEventListener("change", refresh);

    refresh();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
