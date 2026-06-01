// API configuration - change the server URL here or in-app
const DEFAULT_API = "https://wuzfang44xhss51d.xyz/api";

export function getApiUrl() {
  return localStorage.getItem("api_server") || DEFAULT_API;
}

export function setApiUrl(url) {
  localStorage.setItem("api_server", url);
}

export default getApiUrl;
