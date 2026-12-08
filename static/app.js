
const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || "";

const translations = {
  en: {
    languageLabel:"Language", dashboardNav:"Dashboard", logout:"Logout",
    login:"Login", getStarted:"Get started", footerText:"Learn with understanding",
    dashboardEyebrow:"YOUR PERSONAL STUDY SPACE", hello:"Hello",
    heroCopy:"Your learning journey, organised in one place. What would you like to learn today?",
    keepLearning:"Small steps. Big progress.",
    keepLearningText:"Learn at your own pace with your personal AI study partner.",
    askDoubt:"Ask a doubt →", workspace:"YOUR WORKSPACE", learningTools:"Learning tools",
    availableNow:"AVAILABLE NOW", aiTeacher:"AI Teacher",
    aiTeacherDesc:"Ask questions and get clear, step-by-step explanations.",
    startLearning:"Start learning", personalise:"PERSONALISE",
    academicProfile:"Academic profile",
    academicDesc:"Choose your board, class, stream, subjects and language.",
    editProfile:"Edit profile →", comingSoon:"COMING SOON",
    smartNotes:"Smart notes",
    smartNotesDesc:"Turn difficult chapters into easy-to-revise notes.",
    practiceTests:"Practice tests",
    practiceDesc:"Prepare with topic-wise questions and MCQs.",
    inDevelopment:"In development", yourDetails:"YOUR DETAILS",
    profileHint:"Set your academic details so your study experience can be more relevant.",
    board:"Board", classLabel:"Class", stream:"Stream",
    session:"Academic session", preferredLanguage:"Preferred language",
    subjects:"Subjects (comma separated)", saveProfile:"Save profile",
    readyToHelp:"READY WHEN YOU ARE", myAiTutor:"My AI Tutor",
    tutorHint:"Tell your AI teacher what you are learning or where you are stuck.",
    teachingMode:"Teaching mode", modeTeacher:"Explain like a teacher",
    modeStep:"Step-by-step solution", modeSimple:"Simple language",
    modeExam:"Exam-oriented answer", modeConcept:"Concept learning",
    modePractice:"Practice with me", modeQuiz:"Ask me questions",
    modeRevision:"Quick revision", modeCompare:"Compare concepts",
    modeExamples:"Give examples", yourQuestion:"Your question",
    questionPlaceholder:"What would you like to understand?",
    askTeacher:"Ask AI Teacher", learningHistory:"LEARNING HISTORY",
    recentChats:"Recent AI Tutor chats",
    historyLoading:"Loading your recent activity…",
    noHistory:"No recent chats yet. Ask your AI Teacher a question to get started.",
    profileSaved:"Profile saved.", thinking:"Thinking…",
    enterQuestion:"Please enter a question.",
    logoutError:"Could not log out. Please try again.",
    notesGenerating:"Generating your study notes…",
    notesGenerated:"Your notes have been generated and saved.",
    notesLoading:"Loading saved notes…",
    noNotes:"No saved notes yet. Generate your first study note.",
    openNote:"Open", deleteNote:"Delete",
    deletingNote:"Deleting…", noteDeleted:"Note deleted successfully.",
    confirmDelete:"Delete this saved note?",
    enterNotesDetails:"Please enter subject and chapter.",
    notesFailed:"Could not generate notes.",
    notesEmpty:"No note content was returned."
  },

  hi: {
    languageLabel:"भाषा", dashboardNav:"डैशबोर्ड", logout:"लॉग आउट",
    login:"लॉग इन", getStarted:"शुरू करें", footerText:"समझ के साथ सीखें",
    dashboardEyebrow:"आपकी निजी स्टडी स्पेस", hello:"नमस्ते",
    heroCopy:"आपकी पढ़ाई अब एक ही जगह। आज आप क्या सीखना चाहेंगे?",
    keepLearning:"छोटे कदम, बड़ी प्रगति।",
    keepLearningText:"अपने निजी AI स्टडी पार्टनर के साथ अपनी गति से सीखें।",
    askDoubt:"सवाल पूछें →", workspace:"आपका वर्कस्पेस",
    learningTools:"पढ़ाई के टूल", availableNow:"अभी उपलब्ध",
    aiTeacher:"AI शिक्षक",
    aiTeacherDesc:"सवाल पूछें और आसान, चरण-दर-चरण जवाब पाएँ।",
    startLearning:"सीखना शुरू करें", personalise:"अपनी जानकारी भरें",
    academicProfile:"शैक्षणिक प्रोफाइल",
    academicDesc:"अपना बोर्ड, कक्षा, स्ट्रीम, विषय और भाषा चुनें।",
    editProfile:"प्रोफाइल बदलें →", comingSoon:"जल्द आ रहा है",
    smartNotes:"स्मार्ट नोट्स",
    smartNotesDesc:"कठिन अध्यायों को आसान रिवीजन नोट्स में बदलें।",
    practiceTests:"प्रैक्टिस टेस्ट",
    practiceDesc:"विषय के अनुसार प्रश्नों और MCQ से तैयारी करें।",
    inDevelopment:"विकास जारी है", yourDetails:"आपकी जानकारी",
    profileHint:"अपनी पढ़ाई के अनुसार अनुभव पाने के लिए शैक्षणिक जानकारी भरें।",
    board:"बोर्ड", classLabel:"कक्षा", stream:"स्ट्रीम",
    session:"शैक्षणिक सत्र", preferredLanguage:"पसंदीदा भाषा",
    subjects:"विषय (कॉमा से अलग करें)", saveProfile:"प्रोफाइल सेव करें",
    readyToHelp:"जब चाहें, मैं तैयार हूँ", myAiTutor:"मेरा AI शिक्षक",
    tutorHint:"बताएँ कि आप क्या पढ़ रहे हैं या कहाँ अटके हैं।",
    teachingMode:"पढ़ाने का तरीका", modeTeacher:"शिक्षक की तरह समझाएँ",
    modeStep:"चरण-दर-चरण हल", modeSimple:"आसान भाषा",
    modeExam:"परीक्षा के अनुसार उत्तर", modeConcept:"अवधारणा समझें",
    modePractice:"मेरे साथ अभ्यास करें", modeQuiz:"मुझसे सवाल पूछें",
    modeRevision:"त्वरित रिवीजन", modeCompare:"तुलना करके समझाएँ",
    modeExamples:"उदाहरण दें", yourQuestion:"आपका सवाल",
    questionPlaceholder:"आप क्या समझना चाहते हैं?",
    askTeacher:"AI शिक्षक से पूछें", learningHistory:"पढ़ाई का इतिहास",
    recentChats:"हाल की AI Tutor चैट",
    historyLoading:"आपकी हाल की गतिविधि लोड हो रही है…",
    noHistory:"अभी कोई चैट नहीं है। शुरुआत करने के लिए AI शिक्षक से सवाल पूछें।",
    profileSaved:"प्रोफाइल सेव हो गई।", thinking:"सोच रहा हूँ…",
    enterQuestion:"कृपया अपना सवाल लिखें।",
    logoutError:"लॉग आउट नहीं हो पाया। दोबारा कोशिश करें।",
    notesGenerating:"आपके स्टडी नोट्स तैयार हो रहे हैं…",
    notesGenerated:"आपके नोट्स तैयार होकर सेव हो गए हैं।",
    notesLoading:"सेव किए गए नोट्स लोड हो रहे हैं…",
    noNotes:"अभी कोई नोट सेव नहीं है। अपना पहला नोट बनाएँ।",
    openNote:"खोलें", deleteNote:"डिलीट",
    deletingNote:"डिलीट हो रहा है…", noteDeleted:"नोट सफलतापूर्वक डिलीट हो गया।",
    confirmDelete:"क्या आप यह सेव किया हुआ नोट डिलीट करना चाहते हैं?",
    enterNotesDetails:"कृपया विषय और अध्याय लिखें।",
    notesFailed:"नोट्स तैयार नहीं हो सके।",
    notesEmpty:"कोई नोट सामग्री प्राप्त नहीं हुई।"
  }
};

let currentLanguage = localStorage.getItem("study-language") || "en";

function applyLanguage(lang) {
  currentLanguage = lang === "hi" ? "hi" : "en";
  localStorage.setItem("study-language", currentLanguage);
  document.documentElement.lang = currentLanguage;

  const dict = translations[currentLanguage];

  document.querySelectorAll("[data-i18n]").forEach(el => {
    const value = dict[el.dataset.i18n];
    if (value) el.textContent = value;
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    const value = dict[el.dataset.i18nPlaceholder];
    if (value) el.placeholder = value;
  });

  const selector = document.querySelector("#site-language");
  if (selector) selector.value = currentLanguage;
}

async function api(url, method = "GET", data = null) {
  const headers = {"Content-Type": "application/json"};

  if (!["GET", "HEAD", "OPTIONS"].includes(method.toUpperCase())) {
    headers["X-CSRFToken"] = csrfToken;
  }

  const options = {
    method,
    headers,
    credentials: "same-origin"
  };

  if (data !== null) options.body = JSON.stringify(data);

  const response = await fetch(url, options);
  const result = await response.json().catch(() => ({
    error: "Unexpected server response"
  }));

  if (!response.ok) {
    throw new Error(result.error || "Request failed");
  }

  return result;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

document.addEventListener("DOMContentLoaded", () => {
  applyLanguage(currentLanguage);

  const languageSelector = document.querySelector("#site-language");

  if (languageSelector) {
    languageSelector.addEventListener("change", () => {
      applyLanguage(languageSelector.value);
    });
  }

  const profileLanguage = document.querySelector(
    '#profile-form select[name="language"]'
  );

  if (profileLanguage) {
    profileLanguage.addEventListener("change", () => {
      applyLanguage(profileLanguage.value);
    });
  }
});

// Logout
const logoutButton = document.querySelector("#logout-button");

if (logoutButton) {
  logoutButton.addEventListener("click", async () => {
    logoutButton.disabled = true;

    try {
      await api("/api/auth/logout", "POST", {});
      location.replace("/login");
    } catch (error) {
      logoutButton.disabled = false;
      alert(translations[currentLanguage].logoutError);
    }
  });
}

// Registration
const reg = document.querySelector("#register-form");

if (reg) {
  reg.addEventListener("submit", async e => {
    e.preventDefault();
    const output = document.querySelector("#result");

    try {
      await api("/api/auth/register", "POST", formData(reg));
      location.replace("/dashboard");
    } catch (error) {
      if (output) output.textContent = error.message;
    }
  });
}

// Login
const login = document.querySelector("#login-form");

if (login) {
  login.addEventListener("submit", async e => {
    e.preventDefault();
    const output = document.querySelector("#result");

    try {
      await api("/api/auth/login", "POST", formData(login));
      location.replace("/dashboard");
    } catch (error) {
      if (output) output.textContent = error.message;
    }
  });
}

// Academic profile
const profile = document.querySelector("#profile-form");

if (profile) {
  (async () => {
    try {
      const boardData = await api("/api/academics/boards");
      const boardSelect = document.querySelector("#board");

      if (boardSelect && Array.isArray(boardData.boards)) {
        boardSelect.innerHTML = '<option value="">Select board</option>';

        boardData.boards.forEach(board => {
          const option = document.createElement("option");
          option.value = board.code;
          option.textContent = board.name;
          boardSelect.appendChild(option);
        });
      }

      const data = await api("/api/student/profile");

      Object.entries(data).forEach(([key, value]) => {
        const field = profile.elements[key];

        if (field) {
          field.value = Array.isArray(value)
            ? value.join(", ")
            : (value ?? "");
        }
      });

      if (data.language) {
        applyLanguage(data.language);

        const notesLanguage = document.querySelector("#notes-language");
        if (notesLanguage) notesLanguage.value = data.language;
      }

    } catch (error) {
      // Keep the profile form usable.
    }
  })();

  profile.addEventListener("submit", async e => {
    e.preventDefault();

    const data = formData(profile);
    data.class_level = Number(data.class_level);
    data.subjects = (data.subjects || "")
      .split(",")
      .map(x => x.trim())
      .filter(Boolean);

    try {
      await api("/api/student/profile", "PUT", data);

      const output = document.querySelector("#profile-result");
      if (output) {
        output.textContent = translations[currentLanguage].profileSaved;
      }

      applyLanguage(data.language || currentLanguage);

      const notesLanguage = document.querySelector("#notes-language");
      if (notesLanguage) notesLanguage.value = data.language || "en";

    } catch (error) {
      const output = document.querySelector("#profile-result");
      if (output) output.textContent = error.message;
    }
  });
}

// AI Tutor
const ask = document.querySelector("#ask");

if (ask) {
  ask.addEventListener("click", async () => {
    const question = document.querySelector("#question").value.trim();
    const output = document.querySelector("#answer");

    if (!question) {
      output.textContent = translations[currentLanguage].enterQuestion;
      return;
    }

    ask.disabled = true;
    output.textContent = translations[currentLanguage].thinking;

    try {
      const result = await api("/api/tutor/chat", "POST", {
        message: question,
        mode: document.querySelector("#mode").value
      });

      output.textContent =
        result.answer || result.response || "No answer was returned.";

    } catch (error) {
      output.textContent = error.message;
    } finally {
      ask.disabled = false;
    }
  });
}

// AI Smart Notes
const notesForm = document.querySelector("#notes-form");
const notesOutput = document.querySelector("#generated-note");
const notesResult = document.querySelector("#notes-result");
const savedNotes = document.querySelector("#saved-notes");

function showNote(note) {
  if (!notesOutput) return;

  notesOutput.replaceChildren();
  notesOutput.hidden = false;

  const title = document.createElement("h3");
  title.textContent = note.title || note.topic || "Study Notes";

  const details = document.createElement("p");
  details.textContent = `${note.subject || ""} · ${note.topic || ""}`;

  const content = document.createElement("div");
  content.className = "note-content";
  content.style.whiteSpace = "pre-wrap";
  content.textContent = note.content || "";

  notesOutput.append(title, details, content);
  notesOutput.scrollIntoView({behavior: "smooth", block: "start"});
}

async function openSavedNote(noteId) {
  try {
    const note = await api(`/api/notes/${noteId}`);
    showNote(note);
    if (notesResult) notesResult.textContent = "";
  } catch (error) {
    if (notesResult) notesResult.textContent = error.message;
  }
}

async function loadSavedNotes() {
  if (!savedNotes) return;

  savedNotes.textContent = translations[currentLanguage].notesLoading;

  try {
    const data = await api("/api/notes");
    savedNotes.replaceChildren();

    if (!Array.isArray(data.notes) || data.notes.length === 0) {
      const empty = document.createElement("p");
      empty.className = "subtle";
      empty.textContent = translations[currentLanguage].noNotes;
      savedNotes.appendChild(empty);
      return;
    }

    data.notes.forEach(note => {
      const row = document.createElement("article");
      row.className = "recent-item";

      const title = document.createElement("strong");
      title.textContent = note.title;

      const detail = document.createElement("p");
      detail.textContent = `${note.subject} · ${note.topic} · ${note.note_type}`;

      const actions = document.createElement("div");
      actions.style.display = "flex";
      actions.style.gap = "8px";
      actions.style.marginTop = "10px";

      const openButton = document.createElement("button");
      openButton.type = "button";
      openButton.textContent = translations[currentLanguage].openNote;
      openButton.addEventListener("click", () => openSavedNote(note.id));

      const deleteButton = document.createElement("button");
      deleteButton.type = "button";
      deleteButton.textContent = translations[currentLanguage].deleteNote;
      deleteButton.style.background = "#9b3545";

      deleteButton.addEventListener("click", async () => {
        if (!confirm(translations[currentLanguage].confirmDelete)) return;

        deleteButton.disabled = true;

        try {
          await api(`/api/notes/${note.id}`, "DELETE");
          if (notesResult) {
            notesResult.textContent = translations[currentLanguage].noteDeleted;
          }

          if (notesOutput && notesOutput.dataset.noteId === String(note.id)) {
            notesOutput.hidden = true;
            notesOutput.replaceChildren();
          }

          await loadSavedNotes();

        } catch (error) {
          deleteButton.disabled = false;
          if (notesResult) notesResult.textContent = error.message;
        }
      });

      actions.append(openButton, deleteButton);
      row.append(title, detail, actions);
      savedNotes.appendChild(row);
    });

  } catch (error) {
    savedNotes.textContent = error.message;
  }
}

if (notesForm) {
  loadSavedNotes();

  notesForm.addEventListener("submit", async e => {
    e.preventDefault();

    const data = formData(notesForm);
    const button = document.querySelector("#generate-notes");

    if (!data.subject?.trim() || !data.topic?.trim()) {
      notesResult.textContent = translations[currentLanguage].enterNotesDetails;
      return;
    }

    button.disabled = true;
    notesResult.textContent = translations[currentLanguage].notesGenerating;
    notesOutput.hidden = true;

    try {
      const result = await api("/api/notes/generate", "POST", {
        subject: data.subject.trim(),
        topic: data.topic.trim(),
        note_type: data.note_type,
        language: data.language || currentLanguage
      });

      if (!result.note) {
        throw new Error(translations[currentLanguage].notesEmpty);
      }

      showNote(result.note);
      notesOutput.dataset.noteId = String(result.note.id);
      notesResult.textContent = translations[currentLanguage].notesGenerated;

      await loadSavedNotes();

    } catch (error) {
      notesResult.textContent =
        error.message || translations[currentLanguage].notesFailed;
    } finally {
      button.disabled = false;
    }
  });
}

// Recent AI Tutor conversations
const recent = document.querySelector("#recent-conversations");

if (recent) {
  (async () => {
    try {
      const data = await api("/api/student/dashboard");

      const items =
        data.recent_conversations ||
        data.conversations ||
        data.recent ||
        [];

      recent.replaceChildren();

      if (!Array.isArray(items) || items.length === 0) {
        const message = document.createElement("p");
        message.className = "subtle";
        message.textContent = translations[currentLanguage].noHistory;
        recent.appendChild(message);
        return;
      }

      items.slice(0, 5).forEach(item => {
        const row = document.createElement("article");
        row.className = "recent-item";

        const title = document.createElement("strong");
        title.textContent =
          item.title || item.question || "AI Tutor conversation";

        const detail = document.createElement("p");
        detail.textContent = item.created_at || item.updated_at || "";

        row.append(title, detail);
        recent.appendChild(row);
      });

    } catch (error) {
      recent.textContent = translations[currentLanguage].noHistory;
    }
  })();
}

// Progressive Web App service worker
if ("serviceWorker" in navigator && location.protocol === "https:") {
  navigator.serviceWorker.register("/static/sw.js").catch(() => {});
}
