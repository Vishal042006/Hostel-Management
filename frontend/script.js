// =====================================
// GLOBAL CONFIG
// =====================================
const API = "http://127.0.0.1:5000";

// =====================================
// THEME (NO FLASH – BEFORE PAINT)
// =====================================
(() => {
  const savedTheme = localStorage.getItem("theme");
  if (savedTheme === "dark") {
    document.documentElement.classList.add("dark");
  }
})();

function toggleTheme() {
  const html = document.documentElement;
  html.classList.toggle("dark");
  localStorage.setItem(
    "theme",
    html.classList.contains("dark") ? "dark" : "light"
  );
}

// =====================================
// AUTH PROTECTION
// =====================================
(() => {
  const isLoginPage = location.pathname.includes("login.html");
  const loggedIn = localStorage.getItem("loggedIn");
  if (!isLoginPage && !loggedIn) location.replace("login.html");
})();

function logout() {
  logAudit("Admin logged out");
  localStorage.removeItem("loggedIn");
  location.replace("login.html");
}

// =====================================
// UTILITIES
// =====================================
const $ = id => document.getElementById(id);

function showLoading(tbody, cols) {
  tbody.innerHTML = `<tr><td colspan="${cols}" style="text-align:center;">Loading…</td></tr>`;
}

function showEmpty(tbody, cols, message) {
  tbody.innerHTML = `<tr><td colspan="${cols}" style="text-align:center;color:#94a3b8;">${message}</td></tr>`;
}

// =====================================
// ADMIN AUDIT LOGS (UNCHANGED)
// =====================================
function logAudit(action) {
  const logs = JSON.parse(localStorage.getItem("auditLogs") || "[]");
  logs.push({
    time: new Date().toLocaleString(),
    action
  });
  localStorage.setItem("auditLogs", JSON.stringify(logs));
}

// =====================================
// LOGIN
// =====================================
function login() {
  fetch(API + "/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: $("u").value.trim(),
      password: $("p").value.trim()
    })
  })
    .then(res => res.json())
    .then(d => {
      if (d.success) {
        localStorage.setItem("loggedIn", "true");
        logAudit("Admin logged in");
        location.replace("index.html");
      } else {
        alert("Invalid username or password");
      }
    });
}

// =====================================
// ROOMS
// =====================================
function addRoom() {
  fetch(API + "/rooms", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      room_no: $("roomNo").value.trim(),
      capacity: $("capacity").value.trim()
    })
  }).then(() => {
    logAudit("Room added");
    loadRooms();
  });
}

function loadRooms() {
  const tbody = $("roomTable");
  if (!tbody) return;

  showLoading(tbody, 3);

  fetch(API + "/rooms")
    .then(r => r.json())
    .then(data => {
      if (!data.length) {
        showEmpty(tbody, 3, "No rooms added yet");
        return;
      }

      tbody.innerHTML = "";
      data.forEach(r => {
        tbody.innerHTML += `
          <tr>
            <td>${r.room_no}</td>
            <td>${r.capacity}</td>
            <td><span class="status ${r.status.toLowerCase()}">${r.status}</span></td>
          </tr>`;
      });
    });
}

// =====================================
// TENANTS
// =====================================
function addTenant() {
  fetch(API + "/tenants", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: $("tname").value.trim(),
      room_no: $("troom").value.trim(),
      rent: $("trent").value.trim()
    })
  }).then(() => {
    logAudit("Tenant added");
    loadTenants();
  });
}

function loadTenants() {
  const tbody = $("tenantTable");
  if (!tbody) return;

  showLoading(tbody, 4);

  fetch(API + "/tenants")
    .then(r => r.json())
    .then(data => {
      if (!data.length) {
        showEmpty(tbody, 4, "No tenants added yet");
        return;
      }

      tbody.innerHTML = "";
      data.forEach(t => {
        tbody.innerHTML += `
          <tr>
            <td>${t.name}</td>
            <td>${t.room_no}</td>
            <td>₹${t.rent}</td>
            <td><span class="status ${t.paid.toLowerCase()}">${t.paid}</span></td>
          </tr>`;
      });
    });
}

// =====================================
// RENT MANAGEMENT
// =====================================
function payRent(id) {
  fetch(API + "/tenants", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id, paid: "Paid" })
  }).then(() => {
    logAudit("Rent marked paid");
    loadRent();
  });
}

// =====================================
// COMPLAINTS
// =====================================
function resolveComplaint(id) {
  fetch(API + "/complaints", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id })
  }).then(() => {
    logAudit("Complaint resolved");
    loadComplaints();
  });
}

// =====================================
// DASHBOARD RENT CHART (FIXED PROPERLY)
// =====================================
let rentChart = null;

function loadChart() {
  const canvas = $("rentChart");
  if (!canvas) return;

  fetch(API + "/tenants")
    .then(r => r.json())
    .then(data => {
      const paid = data.filter(t => t.paid === "Paid").length;
      const unpaid = data.length - paid;

      if (rentChart) rentChart.destroy();

      rentChart = new Chart(canvas, {
        type: "doughnut",
        data: {
          labels: ["Paid", "Unpaid"],
          datasets: [{
            data: [paid, unpaid],
            backgroundColor: ["#22c55e", "#ef4444"]
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false, // 🔥 CRITICAL FIX
          cutout: "70%",
          plugins: {
            legend: { position: "bottom" },
            tooltip: {
              callbacks: {
                label: ctx => `${ctx.label}: ${ctx.raw}`
              }
            }
          }
        }
      });
    });
}

// =====================================
// ANIMATED COUNTERS (NOW ACTUALLY USED)
// =====================================
function animateCounter(el, target) {
  let count = 0;
  const step = Math.max(1, Math.ceil(target / 40));

  const interval = setInterval(() => {
    count += step;
    if (count >= target) {
      el.innerText = target;
      clearInterval(interval);
    } else {
      el.innerText = count;
    }
  }, 16);
}

// =====================================
// COMPLAINT ANALYTICS CHARTS (FIXED)
// =====================================
let roomChart = null;
let monthlyChart = null;

function loadComplaintCharts() {

  // -------- Complaints per Room --------
  fetch(API + "/analytics/complaints-per-room")
    .then(r => r.json())
    .then(data => {
      if (roomChart) roomChart.destroy();

      roomChart = new Chart($("roomComplaintChart"), {
        type: "bar",
        data: {
          labels: Object.keys(data),
          datasets: [{
            label: "Complaints",
            data: Object.values(data),
            backgroundColor: "#ef4444"
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: ctx => `Complaints: ${ctx.raw}`
              }
            }
          },
          scales: {
            y: { beginAtZero: true }
          }
        }
      });
    });

  // -------- Monthly Complaint Trend --------
  fetch(API + "/analytics/monthly-complaints")
    .then(r => r.json())
    .then(data => {
      if (monthlyChart) monthlyChart.destroy();

      monthlyChart = new Chart($("monthlyComplaintChart"), {
        type: "line",
        data: {
          labels: data.months,
          datasets: [{
            label: "Complaints",
            data: data.counts,
            borderColor: "#60a5fa",
            tension: 0.35,
            fill: false
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            tooltip: {
              callbacks: {
                label: ctx => `Complaints: ${ctx.raw}`
              }
            }
          },
          scales: {
            y: { beginAtZero: true }
          }
        }
      });
    });
}
