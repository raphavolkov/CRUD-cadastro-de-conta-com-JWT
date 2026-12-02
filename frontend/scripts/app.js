document.addEventListener("DOMContentLoaded", async () => {
  const { API_BASE_URL, LOGIN_PAGE_URL, DASHBOARD_PAGE_URL, showToast, readJsonResponse, authenticatedFetch, setupLogoutButton } = window.AuthSystem;

  const registerForm = document.querySelector("#register-form");
  const loginForm = document.querySelector("#login-form");
  const logsTableBody = document.querySelector("#logs-table-body");

  setupLogoutButton();

  if (registerForm) {
    registerForm.addEventListener("submit", async (event) => {
      event.preventDefault();

      const name = document.getElementById("name").value.trim();
      const email = document.getElementById("email").value.trim();
      const password = document.getElementById("password").value;
      const confirmPassword = document.getElementById("confirm-password").value;

      if (!name || !email || !password || !confirmPassword) {
        showToast("Preencha todos os campos.", "error");
        return;
      }

      if (password !== confirmPassword) {
        showToast("As senhas não coincidem.", "error");
        return;
      }

      try {
        const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ name, email, password }),
        });

        const data = await readJsonResponse(response);

        if (response.status === 429) {
          showToast("Muitas tentativas. Aguarde um momento antes de tentar novamente.", "error");
          return;
        }

        if (!response.ok) {
          if (Array.isArray(data.detail)) {
            const messages = data.detail.map((item) => item.msg).join("\n");
            showToast(messages || "Dados inválidos.", "error");
          } else {
            showToast(data.detail || "Erro ao criar conta.", "error");
          }

          return;
        }

        showToast("Cadastro realizado com sucesso!");

        setTimeout(() => {
          window.location.assign(LOGIN_PAGE_URL);
        }, 2000);
      } catch (error) {
        console.error("Erro ao cadastrar:", error);
        showToast("Não foi possível conectar com a API.", "error");
      }
    });
  }

  if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
      event.preventDefault();

      const email = document.querySelector("#email").value.trim();
      const password = document.querySelector("#password").value;

      if (!email || !password) {
        showToast("Preencha todos os campos.", "error");
        return;
      }

      try {
        const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ email, password }),
        });

        const data = await readJsonResponse(response);

        if (response.status === 429) {
          showToast("Muitas tentativas. Aguarde um momento antes de tentar novamente.", "error");
          return;
        }

        if (!response.ok) {
          if (Array.isArray(data.detail)) {
            const messages = data.detail.map((item) => item.msg).join("\n");
            showToast(messages || "Dados inválidos.", "error");
          } else {
            showToast(data.detail || "E-mail ou senha inválidos.", "error");
          }

          return;
        }

        if (typeof data.access_token !== "string" || !data.access_token || typeof data.refresh_token !== "string" || !data.refresh_token) {
          console.error("Resposta inválida recebida no login.");
          showToast("Não foi possível concluir o login. Tente novamente.", "error");
          return;
        }

        localStorage.setItem("token", data.access_token);
        localStorage.setItem("refresh_token", data.refresh_token);

        console.log("Login realizado com sucesso.");

        window.location.replace(DASHBOARD_PAGE_URL);
      } catch (error) {
        console.error("Erro ao fazer login:", error);
        showToast("Não foi possível conectar com a API.", "error");
      }
    });
  }

  if (logsTableBody) {
    const token = localStorage.getItem("token");
    const refreshToken = localStorage.getItem("refresh_token");

    const prevPageButton = document.querySelector("#prev-page");
    const nextPageButton = document.querySelector("#next-page");
    const paginationInfo = document.querySelector("#pagination-info");

    const limit = 10;

    let currentPage = 1;
    let totalPages = null;
    let isLoadingLogs = false;

    if (!token && !refreshToken) {
      window.location.replace(LOGIN_PAGE_URL);
      return;
    }

    try {
      const response = await authenticatedFetch(`${API_BASE_URL}/api/auth/me`, { method: "GET" });

      const data = await readJsonResponse(response);

      if (response.status === 401) {
        return;
      }

      if (!response.ok) {
        showToast(data.detail || "Não foi possível carregar os dados do usuário.", "error");
        return;
      }

      const userEmail = document.querySelector("#user-email");

      if (userEmail) {
        userEmail.textContent = data.email;
      }

      console.log("Usuário logado:", data);

      async function loadLogs(page) {
        if (isLoadingLogs) {
          return;
        }

        isLoadingLogs = true;

        prevPageButton.disabled = true;
        nextPageButton.disabled = true;

        try {
          const logsResponse = await authenticatedFetch(`${API_BASE_URL}/api/auth/logs?page=${page}&limit=${limit}`, { method: "GET" });

          const logs = await readJsonResponse(logsResponse);

          if (logsResponse.status === 429) {
            showToast("Muitas tentativas. Aguarde um momento antes de tentar novamente.", "error");
            return;
          }

          if (!logsResponse.ok) {
            showToast(logs.detail || "Erro ao carregar histórico.", "error");
            return;
          }

          const validPagination =
            Array.isArray(logs.items) &&
            Number.isInteger(logs.page) &&
            logs.page >= 1 &&
            Number.isInteger(logs.pages) &&
            logs.pages >= 0 &&
            Number.isInteger(logs.total) &&
            logs.total >= 0 &&
            (logs.pages === 0 ? logs.total === 0 && logs.items.length === 0 : logs.page <= logs.pages);

          const validItems =
            validPagination &&
            logs.items.every(
              (log) =>
                log &&
                typeof log.name === "string" &&
                typeof log.email === "string" &&
                typeof log.login_at === "string" &&
                (log.logout_at === null || typeof log.logout_at === "string"),
            );

          if (!validItems) {
            console.error("Estrutura inválida recebida no histórico:", logs);
            showToast("Não foi possível interpretar o histórico de acessos.", "error");
            return;
          }

          logsTableBody.innerHTML = "";

          if (logs.items.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 3;
            cell.className = "px-6 py-8 text-center text-gray-500";
            cell.textContent = "Nenhum acesso registrado.";

            row.appendChild(cell);
            logsTableBody.appendChild(row);
          }

          logs.items.forEach((log) => {
            const row = document.createElement("tr");

            row.classList.add("hover:bg-gray-50");

            const parseApiDate = (value) => {
              const hasTimezone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value);
              const date = new Date(hasTimezone ? value : `${value}Z`);

              return Number.isNaN(date.getTime()) ? null : date;
            };

            const loginDate = parseApiDate(log.login_at);
            const logoutDate = log.logout_at ? parseApiDate(log.logout_at) : null;

            const userCell = document.createElement("td");
            userCell.className = "px-6 py-4 font-medium text-gray-900";

            const nameDiv = document.createElement("div");
            nameDiv.textContent = log.name;

            const emailDiv = document.createElement("div");
            emailDiv.className = "text-sm text-gray-500";
            emailDiv.textContent = log.email;

            userCell.appendChild(nameDiv);
            userCell.appendChild(emailDiv);

            const loginCell = document.createElement("td");
            loginCell.className = "px-6 py-4";
            loginCell.textContent = loginDate ? loginDate.toLocaleString("pt-BR") : "Data inválida";

            const logoutCell = document.createElement("td");
            logoutCell.className = `px-6 py-4 ${log.logout_at === null ? "text-green-600" : ""}`;

            logoutCell.textContent = log.logout_at === null ? "Sessão ativa" : logoutDate ? logoutDate.toLocaleString("pt-BR") : "Data inválida";

            row.appendChild(userCell);
            row.appendChild(loginCell);
            row.appendChild(logoutCell);

            logsTableBody.appendChild(row);
          });

          currentPage = logs.page;
          totalPages = logs.pages;

          paginationInfo.textContent = logs.pages === 0 ? "Nenhum registro" : `Página ${logs.page} de ${logs.pages}`;
        } catch (error) {
          console.error("Erro ao carregar histórico:", error);
          showToast("Não foi possível carregar o histórico de acessos.", "error");
        } finally {
          isLoadingLogs = false;

          prevPageButton.disabled = currentPage <= 1;

          nextPageButton.disabled = totalPages === null || totalPages === 0 || currentPage >= totalPages;
        }
      }

      prevPageButton.addEventListener("click", () => {
        if (currentPage > 1) {
          loadLogs(currentPage - 1);
        }
      });

      nextPageButton.addEventListener("click", () => {
        loadLogs(currentPage + 1);
      });

      loadLogs(currentPage);
    } catch (error) {
      console.error("Erro ao carregar dashboard:", error);
      showToast("Não foi possível conectar com a API.", "error");
    }
  }
});
