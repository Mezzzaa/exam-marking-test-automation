// Saving a mark reloads the page. Typed marks for the other students are kept in
// sessionStorage during the reload, so the marker doesn't have to type them again.
const STORAGE_KEY = "unsavedMarks";

const rows = [...document.querySelectorAll(".mark-form")].map((form) => ({
  form,
  studentId: form.querySelector("input[name='student_id']").value,
  input: form.querySelector("input[name='mark']"),
  warning: form.querySelector(".unsaved"),
}));

const isUnsaved = ({ input }) => input.value.trim() !== input.dataset.saved;

// Put back the marks that were typed before the last save.
const unsavedMarks = JSON.parse(sessionStorage.getItem(STORAGE_KEY) ?? "{}");
sessionStorage.removeItem(STORAGE_KEY);
for (const { studentId, input } of rows) {
  if (studentId in unsavedMarks) input.value = unsavedMarks[studentId];
}

for (const row of rows) {
  // Show "Not saved yet" while the typed mark is different from the saved mark.
  const update = () => {
    row.warning.hidden = !isUnsaved(row);
  };
  row.input.addEventListener("input", update);
  // Also check when the page opens, or when the browser's Back button restores a typed mark.
  window.addEventListener("pageshow", update);

  row.form.addEventListener("submit", () => {
    const others = rows.filter((other) => other !== row && isUnsaved(other));
    const marks = Object.fromEntries(others.map((other) => [other.studentId, other.input.value]));
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(marks));
  });
}
