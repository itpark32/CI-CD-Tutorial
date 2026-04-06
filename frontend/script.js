const form = document.getElementById("lead-form");
const statusNode = document.getElementById("form-status");
const submitButton = form.querySelector('button[type="submit"]');
const envNode = document.getElementById("app-env");
const appConfig = window.APP_CONFIG || {
  apiBaseUrl: "",
  appEnv: "dev",
};

if (envNode) {
  envNode.textContent = appConfig.appEnv;
}

const buildApiUrl = (path) => {
  const baseUrl = (appConfig.apiBaseUrl || "").replace(/\/$/, "");
  return `${baseUrl}${path}`;
};

const setStatus = (message, type) => {
  statusNode.textContent = message;
  statusNode.className = "form__status";

  if (type) {
    statusNode.classList.add(`is-${type}`);
  }
};

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const formData = new FormData(form);
  const payload = {
    name: formData.get("name")?.toString().trim() ?? "",
    contact: formData.get("contact")?.toString().trim() ?? "",
    comment: formData.get("comment")?.toString().trim() ?? "",
  };

  submitButton.disabled = true;
  setStatus("Отправляем заявку...", "");

  try {
    const response = await fetch(buildApiUrl("/api/lead"), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      const message = Array.isArray(data.detail)
        ? data.detail.join(". ")
        : data.detail;

      throw new Error(message || "Не удалось отправить заявку. Попробуйте еще раз.");
    }

    form.reset();
    setStatus(data.message || "Заявка отправлена. Мы скоро свяжемся с вами.", "success");
  } catch (error) {
    setStatus(error.message || "Произошла ошибка при отправке формы.", "error");
  } finally {
    submitButton.disabled = false;
  }
});
