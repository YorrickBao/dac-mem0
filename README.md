# DAC Mem0 image

Builds an authenticated Mem0 Python server as an immutable multi-architecture image.

## Source policy

- Upstream repository: `mem0ai/mem0`
- Upstream commit: `50d6f4435b39a94fcc410fc25b45e237849d3bc5`
- Upstream build subtree: `server/`
- Architectures: `linux/amd64`, `linux/arm64`
- Registry: `ghcr.io/yorrickbao/dac-mem0`

The build consumes the upstream Git repository as a checksum-verified BuildKit context. This repository does not mirror or fork Mem0 source.

## Published tags

Each successful build publishes:

- `latest`
- the packaging repository commit SHA
- `mem0-50d6f4435b39`

Deployments should use the manifest digest reported by the workflow rather than a mutable tag.

## Local build

```bash
docker buildx build \
  --build-context 'mem0-server=https://github.com/mem0ai/mem0.git#50d6f4435b39a94fcc410fc25b45e237849d3bc5:server' \
  --platform linux/amd64,linux/arm64 \
  --tag ghcr.io/yorrickbao/dac-mem0:local \
  --push \
  .
```

The image idempotently creates the configured application database and installs the `vector` extension in both PostgreSQL databases before running `alembic upgrade head` and starting the API. The configured PostgreSQL role must be allowed to create the application database and extensions. Runtime secrets and provider credentials must be supplied by the deployment environment and must never be built into the image.
