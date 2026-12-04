const topicInput = document.getElementById("research-topic");
const researchForm = document.getElementById("research-form");
const formMessage = document.getElementById("form-message");

const modal = document.getElementById("modal");
const modalTitle = document.getElementById("modal-title");
const modalCopy = document.getElementById("modal-copy");

const resultSection = document.getElementById("result-section");
const reportContent = document.getElementById("report-content");
const sourcesList = document.getElementById("sources-list");

// RESEARCH PLAN ELEMENTS

const planSection = document.getElementById("plan-section");
const planObjective = document.getElementById("plan-objective");
const planScope = document.getElementById("plan-scope");
const planSubtopics = document.getElementById("plan-subtopics");
const planConsiderations = document.getElementById("plan-considerations");

const researchButton = researchForm.querySelector('button[type="submit"]');

// SUGGESTED TOPICS

document.querySelectorAll(".suggestion-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    topicInput.value = chip.textContent.trim();
    topicInput.focus();
    formMessage.textContent = "";
  });
});

// RESEARCH API CONNECTION

researchForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const topic = topicInput.value.trim();

  if (!topic) {
    formMessage.textContent = "Please enter a research topic to continue.";
    topicInput.focus();
    return;
  }

  researchButton.disabled = true;
  researchButton.textContent = "Researching...";

  formMessage.style.color = "#5836d0";
  formMessage.textContent =
    "ResearchMind is searching the web and generating your report. Please wait.";

  resultSection.hidden = true;
  planSection.hidden = true;

  try {
    const response = await fetch("http://127.0.0.1:8000/api/research", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        query: topic,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Research generation failed.");
    }

    // DISPLAY RESEARCH PLAN

    const plan = data.research_plan;

    if (plan) {
      planObjective.textContent = plan.research_objective || "";
      planScope.textContent = plan.scope || "";

      // Display subtopics and their research questions
      planSubtopics.replaceChildren();

      (plan.subtopics || []).forEach((subtopic) => {
        const container = document.createElement("div");
        container.className = "subtopic-item";

        const heading = document.createElement("h4");
        heading.textContent = subtopic.title;

        const questionList = document.createElement("ul");

        (subtopic.research_questions || []).forEach((question) => {
          const li = document.createElement("li");
          li.textContent = question;
          questionList.appendChild(li);
        });

        container.appendChild(heading);
        container.appendChild(questionList);

        planSubtopics.appendChild(container);
      });

      // Display key considerations
      planConsiderations.replaceChildren();

      (plan.key_considerations || []).forEach((consideration) => {
        const li = document.createElement("li");
        li.textContent = consideration;
        planConsiderations.appendChild(li);
      });

      planSection.hidden = false;
    }

    // DISPLAY REPORT

    reportContent.innerHTML = DOMPurify.sanitize(
      marked.parse(data.report || "No report was generated."),
    );

    // DISPLAY SOURCES

    sourcesList.replaceChildren();

    (data.sources || []).forEach((source) => {
      const li = document.createElement("li");
      const link = document.createElement("a");

      link.textContent = source.title || source.url;
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";

      if (!/^https?:\/\//i.test(source.url || "")) {
        return;
      }

      li.appendChild(link);
      sourcesList.appendChild(li);
    });

    resultSection.hidden = false;

    formMessage.style.color = "#159a68";
    formMessage.textContent =
      "Your research report has been generated successfully!";

    planSection.scrollIntoView({
      behavior: "smooth",
      block: "start",
    });
  } catch (error) {
    formMessage.style.color = "#c0392b";

    formMessage.textContent = "Error: " + error.message;
  } finally {
    researchButton.disabled = false;

    researchButton.innerHTML = "<span>✧</span> Start Research <b>→</b>";
  }
});

// SIDEBAR NAVIGATION

document.querySelectorAll(".nav-link").forEach((link) => {
  link.addEventListener("click", () => {
    document.querySelectorAll(".nav-link").forEach((item) => {
      item.classList.remove("active");
    });

    link.classList.add("active");

    const page = link.dataset.page;

    if (page !== "Home") {
      openModal(page, `${page} section will be implemented in a later step.`);
    }
  });
});

// REPORT BUTTONS

document.querySelectorAll(".report-button").forEach((button) => {
  button.addEventListener("click", () => {
    openModal(
      button.dataset.report,
      "This is a sample dashboard report. Live report history will be connected later.",
    );
  });
});

// VIEW ALL REPORTS

document.getElementById("view-all").addEventListener("click", () => {
  openModal(
    "All Reports",
    "Saved research report history will be implemented later.",
  );
});

// MODAL FUNCTIONS

function openModal(title, message) {
  modalTitle.textContent = title;
  modalCopy.textContent = message;

  modal.classList.add("open");
  modal.setAttribute("aria-hidden", "false");
}

function closeModal() {
  modal.classList.remove("open");
  modal.setAttribute("aria-hidden", "true");
}

document.getElementById("modal-close").addEventListener("click", closeModal);

modal.addEventListener("click", (event) => {
  if (event.target === modal) {
    closeModal();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeModal();
  }
});
