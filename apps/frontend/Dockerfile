FROM nginx:alpine

COPY index.html style.css app.js config.js /usr/share/nginx/html/
COPY --chmod=755 docker-entrypoint.sh /docker-entrypoint.d/40-config.sh

ENV API_URL=http://localhost:8000
EXPOSE 80
