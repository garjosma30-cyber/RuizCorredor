// Formulario de contacto: prepara el envío seguro (token) y envía la consulta a contacto-enviar.php.
(() => {
  'use strict';
  const form = document.querySelector(".contact-form");
  const formNote = document.querySelector(".form-note");

  if (form && formNote) {
    const query = new URLSearchParams(window.location.search);
    const nameField = form.elements.nombre;
    const emailField = form.elements.email;
    const messageField = form.elements.mensaje;
    const privacyField = form.elements.privacidad;
    const csrfField = form.elements.csrf;
    const startedAtField = form.elements.form_started_at;
    const submitButton = form.querySelector('[type="submit"]');
    const submitLabel = form.querySelector("[data-submit-label]");
    const submitProgress = form.querySelector("[data-submit-progress]");
    const messageCount = form.querySelector("[data-message-count]");
    const errorMap = {
      nombre: form.querySelector("#contact-name-error"),
      email: form.querySelector("#contact-email-error"),
      mensaje: form.querySelector("#contact-message-error"),
      privacidad: form.querySelector("#contact-privacy-error"),
    };

    function setStatus(message, state = "") {
      formNote.textContent = message;
      if (state) formNote.dataset.state = state;
      else delete formNote.dataset.state;
    }

    function clearErrors() {
      Object.values(errorMap).forEach((element) => {
        if (element) element.textContent = "";
      });
      [nameField, emailField, messageField, privacyField].forEach((field) => {
        field?.removeAttribute("aria-invalid");
      });
    }

    function setError(fieldName, message) {
      const field = form.elements[fieldName];
      const error = errorMap[fieldName];
      if (error) error.textContent = message;
      field?.setAttribute("aria-invalid", "true");
    }

    function updateMessageCount() {
      if (messageCount && messageField) {
        messageCount.textContent = new Intl.NumberFormat("es-ES").format(messageField.value.length);
      }
    }

    async function loadContactToken(showError = true) {
      try {
        const response = await fetch("contacto-token.php", {
          headers: { Accept: "application/json" },
          credentials: "same-origin",
        });
        if (!response.ok) throw new Error("No se pudo iniciar el formulario");
        const data = await response.json();
        if (!data.csrf || !data.started_at) throw new Error("Respuesta incompleta");
        csrfField.value = data.csrf;
        startedAtField.value = data.started_at;
        return true;
      } catch {
        if (showError) {
          setStatus("No se ha podido preparar el envío. Recarga la página o escríbenos por correo.", "error");
        }
        return false;
      }
    }

    function validateForm() {
      clearErrors();
      const invalidFields = [];
      const name = nameField?.value.trim() || "";
      const message = messageField?.value.trim() || "";

      if (name.length < 2 || name.length > 100) {
        setError("nombre", "Escribe un nombre de entre 2 y 100 caracteres.");
        invalidFields.push(nameField);
      }
      if (!emailField?.value || !emailField.validity.valid) {
        setError("email", "Escribe una dirección de correo válida.");
        invalidFields.push(emailField);
      }
      if (message.length > 1500) {
        setError("mensaje", "El mensaje no puede superar los 1.500 caracteres.");
        invalidFields.push(messageField);
      }
      if (!privacyField?.checked) {
        setError("privacidad", "Debes aceptar la información de privacidad para enviar la consulta.");
        invalidFields.push(privacyField);
      }

      if (invalidFields.length) {
        setStatus("Revisa los campos señalados antes de enviar.", "error");
        invalidFields[0]?.focus();
        return false;
      }
      return true;
    }

    if (query.get("nombre") && nameField) nameField.value = query.get("nombre");

    messageField?.addEventListener("input", updateMessageCount);
    form.addEventListener("input", (event) => {
      const field = event.target;
      if (!(field instanceof HTMLElement) || !field.getAttribute("name")) return;
      const error = errorMap[field.getAttribute("name")];
      if (error) error.textContent = "";
      field.removeAttribute("aria-invalid");
    });

    updateMessageCount();
    loadContactToken();

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!validateForm()) return;
      if (!csrfField.value || !startedAtField.value) {
        const ready = await loadContactToken();
        if (!ready) return;
      }

      form.setAttribute("aria-busy", "true");
      if (submitButton) submitButton.disabled = true;
      if (submitLabel) submitLabel.hidden = true;
      if (submitProgress) submitProgress.hidden = false;
      setStatus("Enviando la consulta de forma segura…", "loading");

      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: { Accept: "application/json" },
          credentials: "same-origin",
        });
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
          Object.entries(data.errors || {}).forEach(([fieldName, message]) => setError(fieldName, message));
          const firstInvalid = form.querySelector('[aria-invalid="true"]');
          firstInvalid?.focus();
          throw new Error(data.message || "No se ha podido enviar la consulta.");
        }

        form.reset();
        updateMessageCount();
        clearErrors();
        setStatus(data.message || "Consulta recibida. Te responderemos lo antes posible.", "success");
        await loadContactToken(false);
      } catch (error) {
        if (formNote.dataset.state !== "success") {
          setStatus(error.message || "No se ha podido enviar la consulta. Inténtalo de nuevo.", "error");
        }
      } finally {
        form.removeAttribute("aria-busy");
        if (submitButton) submitButton.disabled = false;
        if (submitLabel) submitLabel.hidden = false;
        if (submitProgress) submitProgress.hidden = true;
      }
    });
  }
})();
