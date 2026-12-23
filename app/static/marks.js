// Show "Not saved yet" while the typed mark is different from the saved mark.
for (const form of document.querySelectorAll(".mark-form")) {
  const input = form.querySelector("input[name='mark']");
  const warning = form.querySelector(".unsaved");
  const update = () => {
    warning.hidden = input.value.trim() === input.dataset.saved;
  };
  input.addEventListener("input", update);
  // Also check when the page opens, or when the browser's Back button restores a typed mark.
  window.addEventListener("pageshow", update);
}
