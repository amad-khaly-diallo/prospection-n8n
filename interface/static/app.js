// Raccourcis clavier et copie de l'email. Tout fonctionne aussi sans ce script.
(() => {
  const saisie = (cible) => cible.closest("input, textarea, select, [contenteditable]");

  document.addEventListener("keydown", (evt) => {
    if (evt.metaKey || evt.ctrlKey || evt.altKey || saisie(evt.target)) return;
    if (evt.key === "/") {
      const recherche = document.querySelector('.recherche input[type="search"]');
      if (recherche) { evt.preventDefault(); recherche.focus(); recherche.select(); }
      return;
    }
    if (document.body.dataset.page !== "messages") return;
    const lien = { j: "[data-suivant]", ArrowDown: "[data-suivant]", k: "[data-precedent]", ArrowUp: "[data-precedent]" }[evt.key];
    const cible = lien && document.querySelector(lien);
    if (cible) { evt.preventDefault(); window.location.assign(cible.href); }
  });

  // Échap quitte la recherche.
  document.querySelector('.recherche input[type="search"]')?.addEventListener("keydown", (evt) => {
    if (evt.key === "Escape") evt.target.blur();
  });

  // L'élément choisi de la boîte de lecture reste visible dans la liste.
  document.querySelector('.boite-item[aria-current="true"]')?.scrollIntoView({ block: "nearest" });

  document.querySelectorAll("[data-copier-bouton]").forEach((bouton) => {
    bouton.addEventListener("click", async () => {
      const texte = bouton.parentElement.querySelector("[data-copier]")?.textContent.trim();
      if (!texte || !navigator.clipboard) return;
      try {
        await navigator.clipboard.writeText(texte);
        bouton.dataset.copie = "ok";
        bouton.setAttribute("aria-label", "Email copié");
        setTimeout(() => { delete bouton.dataset.copie; bouton.setAttribute("aria-label", "Copier l'email"); }, 1600);
      } catch { /* presse-papiers refusé : rien à faire */ }
    });
  });
})();
