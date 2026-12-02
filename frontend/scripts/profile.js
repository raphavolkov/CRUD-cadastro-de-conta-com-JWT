document.addEventListener("DOMContentLoaded", async () => {
  const { API_BASE_URL, LOGIN_PAGE_URL, showToast, readJsonResponse, authenticatedFetch, setupLogoutButton } = window.AuthSystem;

  const profileForm = document.querySelector("#profile-form");
  const profileName = document.querySelector("#profile-name");
  const profileEmail = document.querySelector("#profile-email");
  const profileCurrentPassword = document.querySelector("#profile-current-password");
  const profilePassword = document.querySelector("#profile-password");
  const profilePasswordConfirm = document.querySelector("#profile-password-confirm");
  const passwordFeedback = document.querySelector("#password-feedback");
  const profileSubmit = document.querySelector("#profile-submit");

  setupLogoutButton();

  if (!profileForm) {
    return;
  }

  const token = localStorage.getItem("token");
  const refreshToken = localStorage.getItem("refresh_token");

  if (!token && !refreshToken) {
    window.location.replace(LOGIN_PAGE_URL);
    return;
  }

  let originalName = "";
  let originalEmail = "";
  let isSubmitting = false;

  function updatePasswordFeedback(message, type = "neutral") {
    passwordFeedback.textContent = message;

    passwordFeedback.classList.remove("text-red-600", "text-green-600", "text-gray-500");

    const colors = {
      error: "text-red-600",
      success: "text-green-600",
      neutral: "text-gray-500",
    };

    passwordFeedback.classList.add(colors[type]);
  }

  function validateForm() {
    const name = profileName.value.trim();
    const email = profileEmail.value.trim();
    const currentPassword = profileCurrentPassword.value;
    const password = profilePassword.value;
    const passwordConfirm = profilePasswordConfirm.value;

    const hasProfileChanges = name !== originalName || email !== originalEmail;

    const hasPasswordInput = currentPassword.length > 0 || password.length > 0 || passwordConfirm.length > 0;

    const validProfile = name.length > 0 && email.length > 0 && profileEmail.checkValidity();

    let validPassword = true;

    if (hasPasswordInput) {
      if (!currentPassword || !password || !passwordConfirm) {
        validPassword = false;
        updatePasswordFeedback("Preencha os três campos de senha.", "error");
      } else if (password.length < 8) {
        validPassword = false;
        updatePasswordFeedback("A nova senha deve ter pelo menos 8 caracteres.", "error");
      } else if (password !== passwordConfirm) {
        validPassword = false;
        updatePasswordFeedback("As novas senhas não coincidem.", "error");
      } else {
        updatePasswordFeedback("As novas senhas coincidem.", "success");
      }
    } else {
      updatePasswordFeedback("As senhas devem coincidir e ter pelo menos 8 caracteres.");
    }

    const hasChanges = hasProfileChanges || hasPasswordInput;

    profileSubmit.disabled = isSubmitting || !hasChanges || !validProfile || !validPassword;

    return !profileSubmit.disabled;
  }

  profileName.addEventListener("input", validateForm);
  profileEmail.addEventListener("input", validateForm);
  profileCurrentPassword.addEventListener("input", validateForm);
  profilePassword.addEventListener("input", validateForm);
  profilePasswordConfirm.addEventListener("input", validateForm);

  try {
    const response = await authenticatedFetch(`${API_BASE_URL}/api/auth/me`, { method: "GET" });

    const data = await readJsonResponse(response);

    if (response.status === 401) {
      return;
    }

    if (!response.ok) {
      showToast(data.detail || "Não foi possível carregar seu perfil.", "error");
      return;
    }

    originalName = data.name;
    originalEmail = data.email;

    profileName.value = originalName;
    profileEmail.value = originalEmail;

    validateForm();
  } catch (error) {
    console.error("Erro ao carregar perfil:", error);
    showToast(error.message || "Não foi possível conectar com a API.", "error");
    return;
  }

  profileForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!validateForm() || isSubmitting) {
      return;
    }

    const name = profileName.value.trim();
    const email = profileEmail.value.trim();
    const currentPassword = profileCurrentPassword.value;
    const password = profilePassword.value;

    const payload = {};

    if (name !== originalName) {
      payload.name = name;
    }

    if (email !== originalEmail) {
      payload.email = email;
    }

    if (password) {
      payload.current_password = currentPassword;
      payload.password = password;
    }

    const changingPassword = Boolean(payload.password);

    const confirmationMessage = changingPassword
      ? "Deseja realmente alterar sua senha? Todas as sessões serão encerradas e você precisará entrar novamente."
      : "Deseja realmente salvar as alterações do seu perfil?";

    if (!window.confirm(confirmationMessage)) {
      return;
    }

    isSubmitting = true;
    validateForm();

    try {
      const response = await authenticatedFetch(`${API_BASE_URL}/api/auth/me`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const result = await readJsonResponse(response);

      if (!response.ok) {
        if (Array.isArray(result.detail)) {
          showToast(result.detail.map((item) => item.msg).join("\n"), "error");
        } else {
          showToast(result.detail || "Erro ao atualizar perfil.", "error");
        }

        return;
      }

      if (changingPassword) {
        localStorage.removeItem("token");
        localStorage.removeItem("refresh_token");
        localStorage.removeItem("loggedUser");

        showToast("Senha alterada com sucesso. Faça login novamente.");

        setTimeout(() => {
          window.location.replace(LOGIN_PAGE_URL);
        }, 2000);

        return;
      }

      originalName = result.name;
      originalEmail = result.email;

      profileName.value = result.name;
      profileEmail.value = result.email;

      profileCurrentPassword.value = "";
      profilePassword.value = "";
      profilePasswordConfirm.value = "";

      const updatedFields = [];

      if (payload.name) {
        updatedFields.push("nome");
      }

      if (payload.email) {
        updatedFields.push("e-mail");
      }

      const successMessage =
        updatedFields.length === 1 ? `${updatedFields[0].charAt(0).toUpperCase()}${updatedFields[0].slice(1)} atualizado com sucesso!` : "Perfil atualizado com sucesso!";

      showToast(successMessage);
    } catch (error) {
      console.error("Erro ao atualizar perfil:", error);
      showToast(error.message || "Não foi possível atualizar o perfil.", "error");
    } finally {
      isSubmitting = false;
      validateForm();
    }
  });
});
