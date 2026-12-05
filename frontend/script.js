const topicInput = document.getElementById("research-topic");
const documentInput = document.getElementById("research-document");
const fileNameDisplay = document.getElementById("file-name");

const researchForm = document.getElementById("research-form");
const formMessage = document.getElementById("form-message");

const modal = document.getElementById("modal");
const modalTitle = document.getElementById("modal-title");
const modalCopy = document.getElementById("modal-copy");

const resultSection = document.getElementById("result-section");
const reportContent = document.getElementById("report-content");
const sourcesList = document.getElementById("sources-list");

// EVIDENCE ANALYSIS ELEMENTS

const evidenceSection = document.getElementById("evidence-section");

const sourceAssessmentsContainer =
  document.getElementById("source-assessments");

const verifiedClaimsContainer = document.getElementById("verified-claims");

// RESEARCH PLAN ELEMENTS

const planSection = document.getElementById("plan-section");
const planObjective = document.getElementById("plan-objective");
const planScope = document.getElementById("plan-scope");
const planSubtopics = document.getElementById("plan-subtopics");
const planConsiderations = document.getElementById("plan-considerations");

const researchButton = researchForm.querySelector('button[type="submit"]');

// HELPER: GET SOURCE NUMBER

function getSourceNumber(source, index) {
  const match = (source.source_id || "").match(/Source\s+(\d+)/i);

  return match ? Number(match[1]) : index + 1;
}

// HELPER: VALIDATE URL

function isValidSourceURL(url) {
  return /^https?:\/\//i.test(url || "");
}

// DISPLAY CLICKABLE INLINE CITATIONS

function makeInlineCitations(sources) {
  const sourceMap = new Map();

  sources.forEach((source, index) => {
    const sourceNumber = getSourceNumber(source, index);

    if (isValidSourceURL(source.url)) {
      sourceMap.set(sourceNumber, source.url);
    }
  });

  const walker = document.createTreeWalker(reportContent, NodeFilter.SHOW_TEXT);

  const textNodes = [];

  while (walker.nextNode()) {
    const node = walker.currentNode;

    if (node.parentElement.closest("a, code, pre")) {
      continue;
    }

    textNodes.push(node);
  }

  textNodes.forEach((node) => {
    const text = node.nodeValue;
    const citationPattern = /\[(\d+)\]/g;

    if (!citationPattern.test(text)) {
      return;
    }

    citationPattern.lastIndex = 0;

    const fragment = document.createDocumentFragment();

    let lastIndex = 0;
    let match;

    while ((match = citationPattern.exec(text)) !== null) {
      fragment.appendChild(
        document.createTextNode(text.slice(lastIndex, match.index)),
      );

      const sourceNumber = Number(match[1]);
      const sourceURL = sourceMap.get(sourceNumber);

      if (sourceURL) {
        const link = document.createElement("a");

        link.textContent = `[${sourceNumber}]`;
        link.href = sourceURL;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.className = "citation-link";

        fragment.appendChild(link);
      } else {
        fragment.appendChild(document.createTextNode(match[0]));
      }

      lastIndex = citationPattern.lastIndex;
    }

    fragment.appendChild(document.createTextNode(text.slice(lastIndex)));

    node.replaceWith(fragment);
  });
}

// DISPLAY REFERENCES

function displaySources(sources) {
  sourcesList.replaceChildren();

  sources.forEach((source, index) => {
    if (!isValidSourceURL(source.url)) {
      return;
    }

    const sourceNumber = getSourceNumber(source, index);

    const li = document.createElement("li");
    const link = document.createElement("a");

    link.textContent = `[${sourceNumber}] ${source.title || source.url}`;
    link.href = source.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";

    li.appendChild(link);
    sourcesList.appendChild(li);
  });
}

// DISPLAY SOURCE CREDIBILITY

function displaySourceAssessments(assessments, sources) {
  sourceAssessmentsContainer.replaceChildren();

  const sourceMap = new Map();

  sources.forEach((source) => {
    sourceMap.set(source.source_id, source);
  });

  if (!assessments.length) {
    sourceAssessmentsContainer.textContent =
      "Source credibility assessments are not available.";
    return;
  }

  assessments.forEach((assessment) => {
    const card = document.createElement("div");
    card.className = "evidence-card";

    const heading = document.createElement("h5");
    heading.textContent = assessment.source_id || "Unknown Source";

    const score = document.createElement("p");
    score.className = "evidence-score";

    const credibilityScore = Number(assessment.credibility_score);

    score.textContent = Number.isFinite(credibilityScore)
      ? `Credibility Score: ${credibilityScore}/10`
      : "Credibility Score: Not available";

    const reason = document.createElement("p");
    reason.textContent = assessment.reason || "No explanation available.";

    card.appendChild(heading);
    card.appendChild(score);
    card.appendChild(reason);

    const source = sourceMap.get(assessment.source_id);

    if (source && isValidSourceURL(source.url)) {
      const link = document.createElement("a");

      link.textContent = "Open Source";
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";

      card.appendChild(link);
    }

    sourceAssessmentsContainer.appendChild(card);
  });
}

// DISPLAY CLAIM VERIFICATION

function displayVerifiedClaims(claims, sources) {
  verifiedClaimsContainer.replaceChildren();

  if (!claims.length) {
    verifiedClaimsContainer.textContent =
      "Claim verification results are not available.";
    return;
  }

  const sourceMap = new Map();

  sources.forEach((source, index) => {
    sourceMap.set(source.source_id, {
      ...source,
      number: getSourceNumber(source, index),
    });
  });

  claims.forEach((item) => {
    const card = document.createElement("div");
    card.className = "evidence-card";

    // CLAIM TEXT

    const claim = document.createElement("p");
    claim.className = "verified-claim";
    claim.textContent = item.claim || "Claim not available.";

    // VERIFICATION STATUS

    const status = document.createElement("span");

    const validStatuses = [
      "supported",
      "partially_supported",
      "unsupported",
      "contradicted",
    ];

    const statusValue = validStatuses.includes(item.status)
      ? item.status
      : "unknown";

    status.className = `verification-status status-${statusValue}`;
    status.textContent = statusValue.replaceAll("_", " ");

    // EVIDENCE SCORE

    const score = document.createElement("p");
    score.className = "evidence-score";

    const evidenceScore = Number(item.evidence_score);

    score.textContent = Number.isFinite(evidenceScore)
      ? `Evidence Score: ${evidenceScore}/10`
      : "Evidence Score: Not available";

    // EXPLANATION

    const explanation = document.createElement("p");
    explanation.textContent = item.explanation || "No explanation available.";

    // SUPPORTING WEB SOURCES

    const sourceIds = Array.isArray(item.source_ids) ? item.source_ids : [];

    const sourcesHeading = document.createElement("strong");
    sourcesHeading.textContent = "Supporting Web Sources:";

    const supportingSources = document.createElement("div");
    supportingSources.className = "supporting-sources";

    if (sourceIds.length === 0) {
      supportingSources.textContent = "No supporting web sources identified.";
    } else {
      sourceIds.forEach((sourceId) => {
        const source = sourceMap.get(sourceId);

        if (source && isValidSourceURL(source.url)) {
          const link = document.createElement("a");

          link.textContent = `[${source.number}]`;
          link.href = source.url;
          link.target = "_blank";
          link.rel = "noopener noreferrer";

          supportingSources.appendChild(link);
        } else {
          const label = document.createElement("span");
          label.textContent = sourceId;

          supportingSources.appendChild(label);
        }
      });
    }

    // UPLOADED DOCUMENT EVIDENCE

    const documentEvidence = Array.isArray(item.document_evidence)
      ? item.document_evidence
      : [];

    if (documentEvidence.length > 0) {
      const documentHeading = document.createElement("strong");
      documentHeading.textContent = "Uploaded Document Evidence:";

      const documentContainer = document.createElement("div");
      documentContainer.className = "supporting-sources";

      documentEvidence.forEach((evidenceText) => {
        const evidenceItem = document.createElement("p");

        evidenceItem.className = "document-evidence-text";
        evidenceItem.textContent = evidenceText;

        documentContainer.appendChild(evidenceItem);
      });

      card.appendChild(documentHeading);
      card.appendChild(documentContainer);
    }

    // ADD ELEMENTS TO CLAIM CARD

    card.appendChild(claim);
    card.appendChild(status);
    card.appendChild(score);
    card.appendChild(explanation);
    card.appendChild(sourcesHeading);
    card.appendChild(supportingSources);

    verifiedClaimsContainer.appendChild(card);
  });
}

// DISPLAY COMPLETE EVIDENCE ANALYSIS

function displayEvidenceAnalysis(data, sources) {
  const assessments = Array.isArray(data.source_assessments)
    ? data.source_assessments
    : [];

  const claims = Array.isArray(data.verified_claims)
    ? data.verified_claims
    : [];

  sourceAssessmentsContainer.replaceChildren();
  verifiedClaimsContainer.replaceChildren();

  if (assessments.length === 0 && claims.length === 0) {
    evidenceSection.hidden = true;
    return;
  }

  displaySourceAssessments(assessments, sources);
  displayVerifiedClaims(claims, sources);

  evidenceSection.hidden = false;
}

// PDF FILE SELECTION

documentInput.addEventListener("change", () => {
  const file = documentInput.files[0];

  if (!file) {
    fileNameDisplay.textContent = "No document selected";
    return;
  }

  fileNameDisplay.textContent = file.name;
  formMessage.textContent = "";
});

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
  const selectedFile = documentInput.files[0];

  if (!topic) {
    formMessage.textContent = "Please enter a research topic to continue.";

    topicInput.focus();
    return;
  }

  // VALIDATE PDF

  if (selectedFile) {
    const isPDF =
      selectedFile.type === "application/pdf" ||
      selectedFile.name.toLowerCase().endsWith(".pdf");

    if (!isPDF) {
      formMessage.style.color = "#c0392b";
      formMessage.textContent = "Please select a valid PDF file.";
      return;
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      formMessage.style.color = "#c0392b";
      formMessage.textContent = "PDF file size must not exceed 10 MB.";
      return;
    }
  }

  researchButton.disabled = true;
  researchButton.textContent = "Researching...";

  formMessage.style.color = "#5836d0";

  formMessage.textContent = selectedFile
    ? "ResearchMind is processing your PDF, searching the web and generating your report. Please wait."
    : "ResearchMind is searching the web and generating your report. Please wait.";

  resultSection.hidden = true;
  planSection.hidden = true;
  evidenceSection.hidden = true;

  try {
    // CREATE MULTIPART FORM DATA

    const formData = new FormData();

    formData.append("query", topic);

    if (selectedFile) {
      formData.append("document", selectedFile);
    }

    // SEND REQUEST TO FASTAPI

    const response = await fetch("http://127.0.0.1:8000/api/research", {
      method: "POST",
      body: formData,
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

      planSubtopics.replaceChildren();

      (plan.subtopics || []).forEach((subtopic) => {
        const container = document.createElement("div");
        container.className = "subtopic-item";

        const heading = document.createElement("h4");
        heading.textContent = subtopic.title || "";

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

      // DISPLAY KEY CONSIDERATIONS

      planConsiderations.replaceChildren();

      (plan.key_considerations || []).forEach((consideration) => {
        const li = document.createElement("li");

        li.textContent = consideration;
        planConsiderations.appendChild(li);
      });

      planSection.hidden = false;
    }

    // DISPLAY SOURCES

    const sources = Array.isArray(data.sources) ? data.sources : [];

    displaySources(sources);

    // DISPLAY REPORT

    const reportHTML = marked.parse(data.report || "No report was generated.");

    reportContent.innerHTML = DOMPurify.sanitize(reportHTML);

    // MAKE INLINE CITATIONS CLICKABLE

    makeInlineCitations(sources);

    // DISPLAY EVIDENCE ANALYSIS

    displayEvidenceAnalysis(data, sources);

    // SHOW RESULT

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
