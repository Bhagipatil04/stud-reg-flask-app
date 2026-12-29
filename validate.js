(function () {
  const form = document.getElementById("studentForm");
  if (!form) return;

  const submitBtn = form.querySelector('button[type="submit"]');
  const originalLabel = submitBtn ? submitBtn.textContent : "";

  window.addEventListener("pageshow", function () {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.textContent = originalLabel;
    }
  });

  const phoneInput = document.getElementById("phone");
  if (phoneInput) {
    phoneInput.addEventListener("input", function () {
      this.value = this.value.replace(/[^0-9]/g, "").slice(0, 10);
    });
  }

  form.addEventListener("submit", function (event) {
    const fields = ["name", "email", "phone", "address"];
    fields.forEach(function (id) {
      const el = document.getElementById(id);
      if (el) el.value = el.value.trim();
    });

    if (!form.checkValidity()) {
      event.preventDefault();
      form.reportValidity();
      return;
    }

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = "Saving...";
    }
  });
})();
