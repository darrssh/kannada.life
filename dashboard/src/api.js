// Talks to Django REST API (apps/editorial/api.py). Anonymous = published only;
// staff (session cookie from Django login) may pass ?status=… to see queues.
async function getJSON(path) {
  const res = await fetch(path, { credentials: "same-origin", headers: { Accept: "application/json" } });
  if (!res.ok) throw new Error(`${res.status} ${path}`);
  return res.json();
}

export const api = {
  categories: () => getJSON("/api/categories/"),
  translations: (params = "") => getJSON(`/api/translations/${params}`),
  articles: () => getJSON("/api/articles/"),
};
