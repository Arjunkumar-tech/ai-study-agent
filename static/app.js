
const csrfToken = document.querySelector(
  'meta[name="csrf-token"]'
)?.content || "";

async function api(url, method = "GET", data = null) {
  const headers = {
    "Content-Type": "application/json"
  };

  if (!["GET", "HEAD", "OPTIONS"].includes(method.toUpperCase())) {
    headers["X-CSRFToken"] = csrfToken;
  }

  const opts = { method, headers };

  if (data !== null) {
    opts.body = JSON.stringify(data);
  }

  const r = await fetch(url, opts);
  const j = await r.json().catch(() => ({
    error: "Unexpected server response"
  }));

  if (!r.ok) {
    throw new Error(j.error || "Request failed");
  }

  return j;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

const reg = document.querySelector("#register-form");

if (reg) {
  reg.addEventListener("submit", async e => {
    e.preventDefault();
    const out = document.querySelector("#result");

    try {
      await api(
        "/api/auth/register",
        "POST",
        formData(reg)
      );
      location.href = "/dashboard";
    } catch (x) {
      out.textContent = x.message;
    }
  });
}

const login = document.querySelector("#login-form");

if (login) {
  login.addEventListener("submit", async e => {
    e.preventDefault();
    const out = document.querySelector("#result");

    try {
      await api(
        "/api/auth/login",
        "POST",
        formData(login)
      );
      location.href = "/dashboard";
    } catch (x) {
      out.textContent = x.message;
    }
  });
}

const profile = document.querySelector("#profile-form");

if (profile) {
  (async () => {
    try {
      const b = await api("/api/academics/boards");

      document.querySelector("#board").innerHTML =
        '<option value="">Select board</option>' +
        b.boards.map(x =>
          `<option value="${x.code}">${x.name}</option>`
        ).join("");

      const p = await api("/api/student/profile");

      for (const [k, v] of Object.entries(p)) {
        const el = profile.elements[k];

        if (el) {
          el.value = Array.isArray(v)
            ? v.join(", ")
            : (v ?? "");
        }
      }
    } catch (e) {}
  })();

  profile.addEventListener("submit", async e => {
    e.preventDefault();

    const d = formData(profile);
    d.class_level = Number(d.class_level);
    d.subjects = d.subjects.split(",")
      .map(x => x.trim())
      .filter(Boolean);

    try {
      await api("/api/student/profile", "PUT", d);
      document.querySelector("#profile-result").textContent =
        "Profile saved.";
    } catch (x) {
      document.querySelector("#profile-result").textContent =
        x.message;
    }
  });
}

const ask = document.querySelector("#ask");

if (ask) {
  ask.addEventListener("click", async () => {
    const q = document.querySelector("#question").value.trim();
    const out = document.querySelector("#answer");

    if (!q) {
      out.textContent = "Please enter a question.";
      return;
    }

    ask.disabled = true;
    out.textContent = "Thinking…";

    try {
      const r = await api(
        "/api/tutor/chat",
        "POST",
        {
          message: q,
          mode: document.querySelector("#mode").value
        }
      );

      out.textContent = r.answer;
    } catch (e) {
      out.textContent = e.message;
    } finally {
      ask.disabled = false;
    }
  });
}

if (
  "serviceWorker" in navigator &&
  location.protocol === "https:"
) {
  navigator.serviceWorker.register(
    "/static/sw.js"
  ).catch(() => {});
}
