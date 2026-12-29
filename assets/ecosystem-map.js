/* Public catalogue hierarchy; no inferred tool-to-tool integration edges. */
(function () {
  "use strict";
  function normalize(value) {
    return String(value || "").normalize("NFKC").toLocaleLowerCase()
      .replace(/\u064a/g, "\u06cc").replace(/\u0643/g, "\u06a9").trim();
  }
  function contains(query, fields) {
    const words = normalize(query).split(/\s+/).filter(Boolean);
    const haystack = normalize(fields.join(" "));
    return words.every(word => haystack.includes(word));
  }
  function stateFromUrl(url, validCategories) {
    const category = url.searchParams.get("category") || "";
    return { q: url.searchParams.get("q") || "", category: validCategories.includes(category) ? category : "" };
  }
  function updateUrl(url, state) {
    if (state.q) url.searchParams.set("q", state.q); else url.searchParams.delete("q");
    if (state.category) url.searchParams.set("category", state.category); else url.searchParams.delete("category");
    return url;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {normalize, contains, stateFromUrl, updateUrl};
  }
  if (typeof document === "undefined") return;
  const form = document.getElementById("map-controls");
  const query = document.getElementById("map-query");
  const categoryInput = document.getElementById("map-category");
  const status = document.getElementById("map-status");
  const empty = document.getElementById("map-empty");
  const groups = Array.from(document.querySelectorAll("#map-groups [data-map-category]"));
  if (!form || !query || !categoryInput || !status || !empty || !groups.length) return;
  const validCategories = groups.map(group => group.dataset.mapCategory);
  function render(syncUrl) {
    const state = {q:query.value.trim(), category:categoryInput.value};
    let total = 0, categoryCount = 0;
    for (const group of groups) {
      const category = group.dataset.mapCategory;
      let count = 0;
      for (const item of group.querySelectorAll("[data-map-tool-id]")) {
        const match = (!state.category || state.category === category) &&
          contains(state.q, [category, item.textContent, item.dataset.mapToolId]);
        item.hidden = !match;
        if (match) count += 1;
      }
      group.hidden = count === 0;
      group.querySelector("[data-map-count]").textContent = String(count);
      if (state.q || state.category) group.open = count > 0;
      if (count) categoryCount += 1;
      total += count;
    }
    status.textContent = document.documentElement.lang==="fa"?total+" ابزار در "+categoryCount+" دسته":total + (total === 1 ? " tool in " : " tools in ") + categoryCount +
      (categoryCount === 1 ? " category." : " categories.");
    empty.hidden = total !== 0;
    if (syncUrl) {
      const url = updateUrl(new URL(window.location.href), state);
      window.history.replaceState(null, "", url);
    }
  }
  function restore() {
    const state = stateFromUrl(new URL(window.location.href), validCategories);
    query.value = state.q;
    categoryInput.value = state.category;
    render(false);
  }
  form.addEventListener("submit", event => {event.preventDefault(); render(true);});
  query.addEventListener("input", () => render(true));
  categoryInput.addEventListener("change", () => render(true));
  form.addEventListener("reset", event => {
    event.preventDefault();
    query.value = ""; categoryInput.value = "";
    groups.forEach(group => {group.open = false;});
    render(true);
  });
  window.addEventListener("popstate", restore);
  restore();
  form.hidden = false;
}());
