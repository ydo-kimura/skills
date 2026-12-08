FROM docker.io/library/node:26.13.1-bookworm-slim@sha256:0042e17d232a87a2cd485be1da7900fca4d10a4ad11b29e9285da1d2e54798c9 AS base

ARG EXPECTED_NODE_VERSION=26.13.1
RUN test "$(node --version)" = "v${EXPECTED_NODE_VERSION}"
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1

FROM base AS build

RUN npm install --global --ignore-scripts --no-audit --no-fund pnpm@11.25.0
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY apps/docs/package.json apps/docs/package.json
RUN pnpm install --filter '@monorepo-starter/docs...' --frozen-lockfile --ignore-scripts
COPY docs/ docs/
COPY apps/docs/ apps/docs/
RUN pnpm --filter @monorepo-starter/docs build

FROM base AS runtime

ENV NODE_ENV=production HOSTNAME=0.0.0.0 PORT=3000
COPY --from=build --chown=node:node /app/apps/docs/.next/standalone ./
COPY --from=build --chown=node:node /app/apps/docs/.next/static ./apps/docs/.next/static
USER node
EXPOSE 3000
CMD ["node", "apps/docs/server.js"]
