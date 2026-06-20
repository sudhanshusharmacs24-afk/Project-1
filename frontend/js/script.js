const API_BASE = window.location.origin;

// ---------- Render courses ----------
async function loadCourses() {
  try {
    const res = await fetch(`${API_BASE}/api/courses`);
    const courses = await res.json();
    const grid = document.getElementById("course-grid");
    grid.innerHTML = courses.map(c => `
      <div class="course-card">
        <div class="course-tag">${c.tag}</div>
        <div class="course-title">${c.title}</div>
        <ul>
          ${c.items.map(item => `<li>${item}</li>`).join("")}
        </ul>
      </div>
    `).join("");
  } catch (err) {
    console.error("Failed to load courses:", err);
  }
}

// ---------- Render testimonials ----------
async function loadTestimonials() {
  try {
    const res = await fetch(`${API_BASE}/api/testimonials`);
    const testimonials = await res.json();
    const grid = document.getElementById("testimonial-grid");
    grid.innerHTML = testimonials.map(t => `
      <div class="testimonial-card">
        <div>
          <div class="stars">${"★".repeat(t.rating)}</div>
          <div class="testimonial-text">${t.text}</div>
        </div>
        <div class="testimonial-footer">
          <span class="avatar-dot"></span>
          <span class="testimonial-name">${t.name}</span>
        </div>
      </div>
    `).join("");
  } catch (err) {
    console.error("Failed to load testimonials:", err);
  }
}

// ---------- Handle inquiry form submit ----------
function setupForm() {
  const form = document.getElementById("inquiry-form");
  const statusEl = document.getElementById("form-status");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    statusEl.textContent = "Submitting...";
    statusEl.className = "form-status";

    const payload = {
      full_name: form.full_name.value.trim(),
      email: form.email.value.trim(),
      phone_number: form.phone_number.value.trim(),
      college_name: form.college_name.value.trim(),
      current_year: form.current_year.value,
      target_company: form.target_company.value.trim() || null,
      message: form.message.value.trim(),
    };

    try {
      const res = await fetch(`${API_BASE}/api/inquiry`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Submission failed");
      }

      statusEl.textContent = "Thanks! Your inquiry has been submitted. I'll get back to you soon.";
      statusEl.className = "form-status success";
      form.reset();
    } catch (err) {
      statusEl.textContent = `Something went wrong: ${err.message}`;
      statusEl.className = "form-status error";
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  loadCourses();
  loadTestimonials();
  setupForm();
});
