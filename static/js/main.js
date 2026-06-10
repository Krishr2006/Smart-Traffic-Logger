/**
 * main.js — Smart Traffic Violation Logger
 * Client-side helpers and UX enhancements.
 */

document.addEventListener("DOMContentLoaded", function () {

  // ── Auto-UPPERCASE vehicle number inputs ──────────────────────────
  document.querySelectorAll("input[name='vehicle_number'], input[name='vehicle']")
    .forEach(function (input) {
      input.addEventListener("input", function () {
        const pos = this.selectionStart;
        this.value = this.value.toUpperCase();
        this.setSelectionRange(pos, pos);
      });
    });


  // ── Auto-dismiss flash alerts after 5 seconds ─────────────────────
  setTimeout(function () {
    document.querySelectorAll(".alert.alert-dismissible").forEach(function (el) {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      if (bsAlert) bsAlert.close();
    });
  }, 5000);


  // ── Confirm before delete (extra guard beyond inline onsubmit) ────
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!confirm(form.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });


  // ── Highlight active nav link based on current path ───────────────
  const currentPath = window.location.pathname;
  document.querySelectorAll(".navbar-nav .nav-link").forEach(function (link) {
    if (link.getAttribute("href") === currentPath) {
      link.classList.add("active");
    }
  });


  // ── Set today's date as default for the date field if empty ───────
  const dateField = document.getElementById("date");
  if (dateField && !dateField.value) {
    const today = new Date().toISOString().split("T")[0];
    dateField.value = today;
  }


  // ── Table row clickable (challan link) ────────────────────────────
  document.querySelectorAll("tr[data-href]").forEach(function (row) {
    row.style.cursor = "pointer";
    row.addEventListener("click", function (e) {
      // Don't navigate if a button/link inside the row was clicked
      if (!e.target.closest("a, button, form")) {
        window.location.href = row.dataset.href;
      }
    });
  });


  // ── Fine amount: format hint as user types ────────────────────────
  const fineInput = document.getElementById("fine_amount");
  if (fineInput) {
    fineInput.addEventListener("blur", function () {
      const val = parseFloat(this.value);
      if (!isNaN(val) && val > 0) {
        // Show a subtle formatted hint in the placeholder area
        this.title = "Fine: ₹" + val.toLocaleString("en-IN");
      }
    });
  }

});
