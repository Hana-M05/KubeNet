#!/bin/sh
# The nginx image runs /docker-entrypoint.d/*.sh before starting nginx.
# Regenerates config.js from the API_URL env var so the same image works anywhere.
cat > /usr/share/nginx/html/config.js <<EOT
window.APP_CONFIG = { API_URL: "${API_URL:-http://localhost:8000}" };
EOT
