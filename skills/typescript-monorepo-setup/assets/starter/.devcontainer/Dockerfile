FROM mcr.microsoft.com/devcontainers/typescript-node:26-bookworm@sha256:37a0de6c51d0154ff7035b7471780b379286637207359e1b852704891452bdbd

USER root
ARG EXPECTED_NODE_VERSION=26.13.1
RUN test "$(node --version)" = "v${EXPECTED_NODE_VERSION}"
RUN npm install --global --ignore-scripts --no-audit --no-fund pnpm@11.25.0
