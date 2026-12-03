const API = window.APP_CONFIG.API_URL.replace(/\/$/, "");
const list = document.getElementById("task-list");
const status = document.getElementById("status");
const form = document.getElementById("task-form");
const input = document.getElementById("title");

async function api(path, options) {
  const res = await fetch(API + path, options);
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.status === 204 ? null : res.json();
}

async function loadTasks() {
  try {
    const tasks = await api("/tasks");
    status.textContent = "";
    list.innerHTML = "";
    for (const t of tasks) {
      const li = document.createElement("li");
      const label = document.createElement("span");
      label.textContent = t.title;
      const small = document.createElement("small");
      small.textContent = new Date(t.created_at).toLocaleString();
      label.appendChild(small);
      const del = document.createElement("button");
      del.textContent = "Delete";
      del.className = "delete";
      del.onclick = () => deleteTask(t.id);
      li.append(label, del);
      list.appendChild(li);
    }
  } catch (err) {
    status.textContent = `Cannot reach backend at ${API} (${err.message})`;
  }
}

async function deleteTask(id) {
  try {
    await api(`/tasks/${id}`, { method: "DELETE" });
  } catch (err) {
    status.textContent = err.message;
  }
  loadTasks();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api("/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: input.value }),
    });
    input.value = "";
  } catch (err) {
    status.textContent = err.message;
  }
  loadTasks();
});

loadTasks();
