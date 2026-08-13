const API = "/api";

function setTheme(t) {
  document.documentElement.setAttribute("data-theme", t);
  localStorage.setItem("ec-theme", t);
}

function show(el, on) {
  document.getElementById(el).style.display = on ? "block" : "none";
}

function bindRecovery() {
  const loginForm = document.getElementById("loginForm");
  const recoverForm = document.getElementById("recoverForm");
  const resetForm = document.getElementById("resetForm");
  const sub = document.getElementById("loginSub");
  const errLogin = document.getElementById("error");
  const errRecover = document.getElementById("recoverError");
  const errReset = document.getElementById("resetError");

  const showLogin = (clear) => {
    show("loginForm", true);
    show("recoverForm", false);
    show("resetForm", false);
    sub.textContent = "Ingresa con tus credenciales institucionales";
    if (clear) [errLogin, errRecover, errReset].forEach((e) => (e.textContent = ""));
  };

  document.getElementById("forgotLink").addEventListener("click", (e) => {
    e.preventDefault();
    show("loginForm", false);
    show("recoverForm", true);
    show("resetForm", false);
    sub.textContent = "Recupera el acceso a tu cuenta";
  });
  document.getElementById("backToLogin").addEventListener("click", (e) => {
    e.preventDefault();
    showLogin(true);
  });
  document.getElementById("backToLogin2").addEventListener("click", (e) => {
    e.preventDefault();
    showLogin(true);
  });

  recoverForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    errRecover.textContent = "";
    const email = document.getElementById("recoverEmail").value.trim();
    const tenant = document.getElementById("recoverTenant").value.trim();
    const btn = document.getElementById("recoverRequestBtn");
    btn.disabled = true; btn.classList.add("loading");
    try {
      const res = await fetch(`${API}/auth/recover`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Tenant-Subdomain": tenant },
        body: JSON.stringify({ email, tenant_subdomain: tenant }),
      });
      const data = await res.json();
      if (!res.ok) { errRecover.textContent = data.message || "No se pudo procesar la solicitud"; return; }
      // En desarrollo el proveedor de correo es mock y el token viaja en la respuesta.
      if (data.data && data.data.token) {
        document.getElementById("resetToken").value = data.data.token;
      }
      show("recoverForm", false);
      show("resetForm", true);
      sub.textContent = "Ingresa el código y tu nueva contraseña";
    } catch (err) {
      errRecover.textContent = "No se pudo conectar con el servidor";
    } finally {
      btn.disabled = false; btn.classList.remove("loading");
    }
  });

  resetForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    errReset.textContent = "";
    const token = document.getElementById("resetToken").value.trim();
    const newPassword = document.getElementById("newPassword").value;
    const btn = document.getElementById("resetConfirmBtn");
    btn.disabled = true; btn.classList.add("loading");
    try {
      const res = await fetch(`${API}/auth/recover/confirm`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, new_password: newPassword }),
      });
      const data = await res.json();
      if (!res.ok) { errReset.textContent = data.message || "No se pudo restablecer la contraseña"; return; }
      document.getElementById("username").value = "";
      showLogin(true);
      document.getElementById("error").textContent = "Contraseña actualizada. Inicia sesión con la nueva clave.";
      document.getElementById("error").classList.add("active");
    } catch (err) {
      errReset.textContent = "No se pudo conectar con el servidor";
    } finally {
      btn.disabled = false; btn.classList.remove("loading");
    }
  });
}

document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("error");
  errorEl.textContent = "";
  errorEl.classList.remove("active");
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
      errorEl.classList.add("active");
      return;
    }
    if (data.data.mfa_required) {
      localStorage.setItem("ec-mfa-token", data.data.mfa_token);
      window.location.href = "mfa.html";
      return;
    }
    const { access_token, refresh_token } = data.data;
    localStorage.setItem("ec-access", access_token);
    localStorage.setItem("ec-refresh", refresh_token);
    localStorage.setItem("ec-tenant", payload.tenant_subdomain);
    window.location.href = "index.html";
  } catch (err) {
    errorEl.textContent = "No se pudo conectar con el servidor";
    errorEl.classList.add("active");
  }
});

bindRecovery();
