FROM oven/bun:1.3.12 AS bun-tools

FROM bun-tools AS build

WORKDIR /app

COPY package.json bun.lock /app/
COPY frontend/package.json /app/frontend/
COPY packages/react-email/package.json /app/packages/react-email/

WORKDIR /app/frontend

RUN bun install --frozen-lockfile --filter frontend

COPY ./frontend /app/frontend

# Build-time settings, baked into the browser bundle (both optional):
# an API on another domain (empty: same origin, /api) and the CDN serving the
# built assets (empty: served by this server)
ARG VITE_API_URL=
ARG VITE_ASSETS_URL=

RUN bun run build


FROM node:22.23.4-bookworm-slim

WORKDIR /app

COPY package.json bun.lock /app/
COPY frontend/package.json /app/frontend/
COPY packages/react-email/package.json /app/packages/react-email/

WORKDIR /app/frontend

# Bun resolves the workspace lock; Node serves the React DOM SSR bundle.
RUN --mount=type=bind,from=bun-tools,source=/usr/local/bin/bun,target=/usr/local/bin/bun \
    bun install --frozen-lockfile --filter frontend --production

COPY --from=build /app/frontend/dist /app/frontend/dist

ENV NODE_ENV=production
ENV PORT=3000

EXPOSE 3000

CMD ["npm", "run", "start"]
