/**
 * Returns true if text is not empty (after trimming whitespace).
 *
 * @param {string} text
 * @returns {boolean}
 */
function isFilled(text) {
  return text.trim() !== "";
}

function isValidEmail(text) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(text.trim());
}

function isValidPhoneNumber(text) {
  return /^(?:\+\d{2})?[0-9 -]+$/.test(text.trim());
}

function isFieldValid(field) {
  const value = field.value ?? "";
  const required = field.dataset.required === "true";

  if (required && !isFilled(value)) {
    return false;
  }

  if (!isFilled(value)) {
    return true;
  }

  if (field.type === "email") {
    return isValidEmail(value);
  }

  if (field.type === "tel") {
    return isValidPhoneNumber(value);
  }

  return true;
}

function getErrorMessage(field) {
  const value = field.value ?? "";
  const required = field.dataset.required === "true";

  if (required && !isFilled(value)) {
    return "Mandatory field";
  }

  if (!isFilled(value)) {
    return "";
  }

  if (field.type === "email" && !isValidEmail(value)) {
    return "Invalid email address";
  }

  if (field.type === "tel" && !isValidPhoneNumber(value)) {
    return "Invalid phone number";
  }

  return "";
}

function updateFieldState(field) {
  const errorId = "error_" + field.id.split("_")[1];
  const errorSpan = document.getElementById(errorId);
  const message = getErrorMessage(field);

  if (message) {
    field.classList.add("field-error");
    if (errorSpan) {
      errorSpan.classList.add("visible");
      errorSpan.textContent = message;
    }
  } else {
    field.classList.remove("field-error");
    if (errorSpan) {
      errorSpan.classList.remove("visible");
      errorSpan.textContent = "";
    }
  }
}

/**
 * Wire up blur/input validation for all required fields on the page.
 * Called once the DOM is ready.
 */
function initRequiredFieldValidation() {
  document.querySelectorAll("input, textarea").forEach(function (field) {
    if (!field.id || !field.id.startsWith("question_")) {
      return;
    }

    field.addEventListener("blur", function () {
      updateFieldState(field);
    });

    field.addEventListener("input", function () {
      updateFieldState(field);
    });
  });
}

// Allow both browser usage and Node.js/Jest imports
if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    isFilled,
    isValidEmail,
    isValidPhoneNumber,
    isFieldValid,
    getErrorMessage,
  };
}