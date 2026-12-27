// Purpose: one place that knows the address of the API and the password.
// * Added in 08.04.

// Online: the address from .env.production. On your laptop it's empty, and Vite forwards /api to Python.
const API_URL = import.meta.env.VITE_API_URL ?? "";

export async function callApi(path: string, options: RequestInit = {}): Promise<Response> {
  const headers = new Headers(options.headers);
  const password = sessionStorage.getItem("password");
  // The API checks only the password, so the user name can be anything.
  if (password) headers.set("Authorization", "Basic " + btoa("northstar:" + password));

  const response = await fetch(API_URL + path, { ...options, headers });
  if (response.status !== 401) return response;

  // * 401: no password yet, or a wrong one. Ask for it, and try again.
  const typed = window.prompt("Password");
  if (!typed) return response;
  sessionStorage.setItem("password", typed);
  return callApi(path, options);
}
