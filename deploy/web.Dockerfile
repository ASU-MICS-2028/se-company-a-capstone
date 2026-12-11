# The web image for the demo host (#113): Node builds the staff board and patient page, then Caddy serves them
# and passes /api to the backend. Build context: the repo root, so /.dockerignore decides what gets in.
FROM node:22-slim AS build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
# Talk to the real backend through Caddy's /api. The staff token is never built in: it reaches the board by a
# link (decisions/2026-12-10-the-staff-token-reaches-the-board-by-a-link-fragment.md). Setting it empty here
# also beats any .env file that slipped past .dockerignore, because Vite lets the environment win.
ENV VITE_API_BASE_URL=/api VITE_STAFF_TOKEN=
RUN npm run build

FROM caddy:2
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /frontend/dist /srv
