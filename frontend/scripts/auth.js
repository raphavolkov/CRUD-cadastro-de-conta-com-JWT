(() => {
  const API_BASE_URL = (window.APP_CONFIG?.API_BASE_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
  const LOGIN_PAGE_URL = "./login.html";
  const DASHBOARD_PAGE_URL = "./dashboard.html";

  let refreshPromise = null;

  function showToast(message, type = "success") {
    let container = document.querySelector("#toast-container");

    if (!container) {
      container = document.createElement("div");
      container.id = "toast-container";
      container.className = "fixed top-4 right-4 z-50 flex flex-col gap-2";
      document.body.appendChild(container);
    }

    const colors = {
      success: "bg-green-600",
      error: "bg-red-600",
    };

    const toast = document.createElement("div");

    toast.className = `${colors[type]} text-white px-4 py-3 rounded-lg shadow-lg whitespace-pre-line transition-opacity duration-300`;
    toast.textContent = message;

    container.appendChild(toast);

    setTimeout(() => {
      toast.classList.add("opacity-0");

      setTimeout(() => toast.remove(), 300);
    }, 3000);
  }

  async function readJsonResponse(response) {
    try {
      return await response.json();
    } catch {
      return {};
    }
  }

  async function refreshAccessToken() {
    if (refreshPromise) {
      return refreshPromise;
    }

    refreshPromise = (async () => {
      const refreshToken = localStorage.getItem("refresh_token");

      if (!refreshToken) {
        return { success: false, invalidSession: true };
      }

      try {
        const response = await fetch(`${API_BASE_URL}/api/auth/refresh`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            refresh_token: refreshToken,
          }),
        });

        if (response.status === 401) {
          return { success: false, invalidSession: true };
        }

        if (!response.ok) {
          console.error("Falha ao renovar tokens:", response.status);
          return { success: false, invalidSession: false };
        }

        const data = await readJsonResponse(response);

        if (typeof data.access_token !== "string" || !data.access_token || typeof data.refresh_token !== "string" || !data.refresh_token) {
          console.error("Resposta inválida ao renovar tokens.");
          return { success: false, invalidSession: false };
        }

        localStorage.setItem("token", data.access_token);
        localStorage.setItem("refresh_token", data.refresh_token);

        return { success: true, invalidSession: false };
      } catch (error) {
        console.error("Erro ao renovar os tokens:", error);
        return { success: false, invalidSession: false };
      }
    })();

    try {
      return await refreshPromise;
    } finally {
      refreshPromise = null;
    }
  }

  async function authenticatedFetch(url, options = {}) {
    const sendRequest = () => {
      const token = localStorage.getItem("token");
      const headers = { ...options.headers };

      if (token) {
        headers.Authorization = `Bearer ${token}`;
      }

      return fetch(url, {
        ...options,
        headers,
      });
    };

    const clearSession = () => {
      localStorage.removeItem("token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("loggedUser");

      window.location.replace(LOGIN_PAGE_URL);
    };

    let response = await sendRequest();

    if (response.status !== 401) {
      return response;
    }

    const refreshResult = await refreshAccessToken();

    if (!refreshResult.success) {
      if (refreshResult.invalidSession) {
        clearSession();
        return response;
      }

      throw new Error("Não foi possível renovar a sessão temporariamente. Tente novamente.");
    }

    response = await sendRequest();

    if (response.status === 401) {
      clearSession();
    }

    return response;
  }

  async function setupLogoutButton() {
    const logoutButton = document.querySelector("#logout-btn");

    if (!logoutButton) {
      return;
    }

    let isLoggingOut = false;

    logoutButton.addEventListener("click", async () => {
      if (isLoggingOut) {
        return;
      }

      const token = localStorage.getItem("token");

      if (!token) {
        window.location.replace(LOGIN_PAGE_URL);
        return;
      }

      isLoggingOut = true;
      logoutButton.disabled = true;

      try {
        const response = await authenticatedFetch(`${API_BASE_URL}/api/auth/logout`, { method: "POST" });

        const data = await readJsonResponse(response);

        if (!response.ok) {
          showToast(data.detail || "Erro ao sair da conta.", "error");
          return;
        }

        localStorage.removeItem("token");
        localStorage.removeItem("refresh_token");
        localStorage.removeItem("loggedUser");

        showToast("Você saiu da conta.");

        setTimeout(() => {
          window.location.replace(LOGIN_PAGE_URL);
        }, 1500);
      } catch (error) {
        console.error("Erro ao fazer logout:", error);
        showToast("Não foi possível conectar com a API.", "error");
      } finally {
        if (localStorage.getItem("token")) {
          isLoggingOut = false;
          logoutButton.disabled = false;
        }
      }
    });
  }

  window.AuthSystem = Object.freeze({
    API_BASE_URL,
    LOGIN_PAGE_URL,
    DASHBOARD_PAGE_URL,
    showToast,
    readJsonResponse,
    authenticatedFetch,
    setupLogoutButton,
  });
})();
