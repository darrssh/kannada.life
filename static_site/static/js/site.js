// kannada.life — tiny progressive enhancements only (public pages must work without JS).
document.addEventListener("DOMContentLoaded", function () {
  // Document checklist: persist ticks locally so a villager can resume later.
  document.querySelectorAll(".checklist input[type=checkbox]").forEach(function (box) {
    var key = "kl-check-" + box.dataset.key;
    try { box.checked = localStorage.getItem(key) === "1"; } catch (e) {}
    box.addEventListener("change", function () {
      try { localStorage.setItem(key, box.checked ? "1" : "0"); } catch (e) {}
    });
  });
});
