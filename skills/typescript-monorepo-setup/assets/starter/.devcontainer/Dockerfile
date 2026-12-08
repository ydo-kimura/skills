FROM ghcr.io/aquasecurity/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 AS trivy

FROM mcr.microsoft.com/devcontainers/typescript-node:26-bookworm@sha256:37a0de6c51d0154ff7035b7471780b379286637207359e1b852704891452bdbd

USER root
ARG EXPECTED_NODE_VERSION=26.13.1
RUN test "$(node --version)" = "v${EXPECTED_NODE_VERSION}"
RUN npm install --global --ignore-scripts --no-audit --no-fund pnpm@11.25.0

COPY --from=trivy /usr/local/bin/trivy /usr/local/bin/trivy
ARG EXPECTED_TRIVY_VERSION=0.77.0
RUN test "$(trivy --version | sed -n 's/^Version: //p')" = "$EXPECTED_TRIVY_VERSION"
