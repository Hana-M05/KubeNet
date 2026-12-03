// Default config for local development. In the container this file is regenerated
// at startup from the API_URL environment variable (see docker-entrypoint.sh).
// API_URL is called by the BROWSER, so it must be reachable from the user's machine.
window.APP_CONFIG = {
  API_URL: "http://localhost:8000",
};
