/**
 * TalentEdge — Main JavaScript
 * Handles task toggling, resource filtering, star rating UI,
 * employee search, and flash message auto-dismiss.
 */

/* ── Task Toggle (AJAX) ──────────────────────────────────── */
/**
 * Called when an employee clicks a task card.
 * Sends a POST to /task/toggle/<id> and updates the UI without page reload.
 */
function toggleTask(taskId, cardElement) {
  // Show loading state briefly
  cardElement.style.opacity = "0.6";
  cardElement.style.pointerEvents = "none";

  fetch(`/task/toggle/${taskId}`, {
    method: "POST",
    headers: { "X-Requested-With": "XMLHttpRequest" }
  })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        // Toggle visual state of the task card
        const isNowDone = cardElement.classList.toggle("task-done");

        // Update checkbox icon
        const checkboxIcon = cardElement.querySelector(".checkbox-icon");
        if (checkboxIcon) checkboxIcon.textContent = isNowDone ? "✓" : "";

        // Update task title strikethrough and status badge
        const taskTitle  = cardElement.querySelector(".task-title");
        const statusBadge = cardElement.querySelector(".status-badge");

        if (isNowDone) {
          if (taskTitle)   taskTitle.style.textDecoration = "line-through";
          if (statusBadge) {
            statusBadge.textContent = "Done";
            statusBadge.className   = "status-badge done";
          }
        } else {
          if (taskTitle)   taskTitle.style.textDecoration = "";
          if (statusBadge) {
            statusBadge.textContent = "Pending";
            statusBadge.className   = "status-badge pending";
          }
        }

        // Update progress bar and stats
        updateProgressUI(data.completed, data.total, data.percent);
      }
    })
    .catch(err => {
      console.error("Error toggling task:", err);
      alert("Something went wrong. Please refresh the page.");
    })
    .finally(() => {
      cardElement.style.opacity = "";
      cardElement.style.pointerEvents = "";
    });
}

/**
 * Updates the progress bar, stats, and label on the employee dashboard.
 */
function updateProgressUI(completed, total, percent) {
  // Progress bar fill
  const bar = document.getElementById("main-progress-bar");
  if (bar) bar.style.width = percent + "%";

  // Stat cards
  const statCompleted = document.getElementById("stat-completed");
  if (statCompleted) statCompleted.textContent = completed;

  const statRemaining = document.getElementById("stat-remaining");
  if (statRemaining) statRemaining.textContent = total - completed;

  const statPercent = document.getElementById("stat-percent");
  if (statPercent) statPercent.textContent = percent + "%";

  // Progress label
  const label = document.getElementById("progress-label");
  if (label) label.textContent = `${completed} of ${total} tasks complete`;

  // Show completion banner if 100%
  if (percent === 100) {
    const existing = document.querySelector(".completion-banner");
    if (!existing) {
      const banner = document.createElement("div");
      banner.className = "completion-banner";
      banner.innerHTML = `
        <span class="completion-icon">🎉</span>
        <div>
          <strong>Congratulations! You've completed all onboarding tasks!</strong>
          <p>You're all set. Don't forget to submit your feedback if you haven't already.</p>
        </div>
      `;
      document.querySelector(".page-container").appendChild(banner);
    }
  }
}

/* ── Resource Filtering ──────────────────────────────────── */
/**
 * Filters resource cards by category when a filter button is clicked.
 */
function filterResources(category, buttonEl) {
  // Update active button
  document.querySelectorAll(".filter-btn").forEach(btn => btn.classList.remove("active"));
  buttonEl.classList.add("active");

  // Show/hide resource cards
  document.querySelectorAll(".resource-card").forEach(card => {
    if (category === "all" || card.dataset.category === category) {
      card.style.display = "";
    } else {
      card.style.display = "none";
    }
  });
}

/* ── Employee Table Search ───────────────────────────────── */
/**
 * Filters the HR employee table by name or department.
 */
function searchEmployees() {
  const query = document.getElementById("employee-search").value.toLowerCase();
  const rows  = document.querySelectorAll("#employee-table tbody tr");

  rows.forEach(row => {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(query) ? "" : "none";
  });
}

/* ── Star Rating UI ──────────────────────────────────────── */
/**
 * Sets up the star rating widget on the feedback form.
 * Highlights stars on hover and selection.
 */
function initStarRating() {
  const ratingLabels = document.querySelectorAll(".star-label");
  const ratingText   = document.getElementById("rating-text");
  if (!ratingLabels.length) return;

  const ratingMessages = {
    1: "Poor — significant improvements needed",
    2: "Fair — below expectations",
    3: "Okay — met basic expectations",
    4: "Good — above expectations",
    5: "Excellent — outstanding experience! 🌟"
  };

  ratingLabels.forEach((label, index) => {
    const input = label.querySelector("input");
    const value = index + 1;

    // Hover: highlight this star and all before it
    label.addEventListener("mouseenter", () => {
      ratingLabels.forEach((l, i) => {
        l.classList.toggle("active", i <= index);
      });
      if (ratingText) ratingText.textContent = ratingMessages[value];
    });

    // Mouseleave: reset to currently selected
    label.addEventListener("mouseleave", () => {
      const checked = document.querySelector(".star-input:checked");
      const checkedVal = checked ? parseInt(checked.value) : 0;
      ratingLabels.forEach((l, i) => {
        l.classList.toggle("active", i < checkedVal);
      });
      if (ratingText) ratingText.textContent = checkedVal ? ratingMessages[checkedVal] : "Select a rating";
    });

    // Click: persist selection
    input.addEventListener("change", () => {
      ratingLabels.forEach((l, i) => {
        l.classList.toggle("active", i < value);
      });
      if (ratingText) ratingText.textContent = ratingMessages[value];
    });
  });
}

/* ── Flash Message Auto-Dismiss ──────────────────────────── */
/**
 * Automatically removes flash messages after 4 seconds.
 */
function initFlashMessages() {
  const flashes = document.querySelectorAll(".flash");
  flashes.forEach(flash => {
    setTimeout(() => {
      flash.style.transition = "opacity .4s ease";
      flash.style.opacity    = "0";
      setTimeout(() => flash.remove(), 400);
    }, 4000);
  });
}

/* ── Progress Bar Animation ──────────────────────────────── */
/**
 * Animates progress bars from 0 to their target width on page load.
 */
function animateProgressBars() {
  document.querySelectorAll(".progress-bar-fill, .table-progress-bar").forEach(bar => {
    const target = bar.style.width;
    bar.style.width = "0";
    setTimeout(() => { bar.style.width = target; }, 100);
  });
}

/* ── Modals ──────────────────────────────────────────────── */
/**
 * Opens a modal by ID
 */
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.style.display = "block";
}

/**
 * Closes a modal by ID
 */
function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.style.display = "none";
}

// Close modals when clicking outside of them
window.onclick = function(event) {
  if (event.target.classList.contains("modal")) {
    event.target.style.display = "none";
  }
}

/* ── Init ────────────────────────────────────────────────── */
document.addEventListener("DOMContentLoaded", () => {
  initFlashMessages();
  initStarRating();
  animateProgressBars();
});
