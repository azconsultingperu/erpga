const API = "/api";

function setTheme(t) {
  document.documentElement.setAttribute("data-theme", t);
  localStorage.setItem("ec-theme", t);
}

document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("error");
  errorEl.textContent = "";
  const payload = {
    username: document.getElementById("username").value.trim(),
    password: document.getElementById("password").value,
    tenant_subdomain: document.getElementById("tenant").value.trim(),
  };
  try {
    const res = await fetch(`${API}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Tenant-Subdomain": payload.tenant_subdomain },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok || !data.data) {
      errorEl.textContent = data.message || "Credenciales inválidas";
      return;
    }
    const { access_token, refresh_token } = data.data;
    localStorage.setItem("ec-access", access_token);
    localStorage.setItem("ec-refresh", refresh_token);
    localStorage.setItem("ec-tenant", payload.tenant_subdomain);
    window.location.href = "index.html";
  } catch (err) {
    errorEl.textContent = "No se pudo conectar con el servidor";
  }
});
