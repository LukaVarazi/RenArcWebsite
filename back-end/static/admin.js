document.addEventListener("DOMContentLoaded", function () {
  // Handle Download Button
  document.querySelectorAll(".download-btn").forEach((btn) => {
    btn.addEventListener("click", function (e) {
      e.preventDefault();
      const row = btn.closest("tr");
      const status = row.querySelector(".status-badge");

      if (status.textContent.trim() === "Received") {
        status.textContent = "Pending";
        status.className = "badge bg-warning text-dark status-badge";
      }

      // Add actual file download logic here if needed
    });
  });

  // Handle Complete Button
  document.querySelectorAll(".complete-btn").forEach((btn) => {
    btn.addEventListener("click", function () {
      if (btn.textContent.trim() === "Complete") {
        btn.textContent = "Confirm?";
        btn.classList.remove("btn-outline-success");
        btn.classList.add("btn-outline-danger");
      } else if (btn.textContent.trim() === "Confirm?") {
        const row = btn.closest("tr");
        const status = row.querySelector(".status-badge");

        status.textContent = "Reviewed";
        status.className = "badge bg-success status-badge";

        btn.textContent = "Done";
        btn.classList.remove("btn-outline-danger");
        btn.classList.add("btn-success");
        btn.disabled = true;
      }
    });
  });
});
