---
name: go-service-builder
description: Scaffold or extend a Go HTTP service, adaptor, orchestrator, message consumer or batch job and its optional Kustomize manifests. Supports code-only and deployment-only work. ใช้สร้างหรือขยายบริการ Go และชุด Kustomize ไม่ต้องสร้างไฟล์เมื่อขอรีวิวอย่างเดียว
---

# Go Service Builder

Use this skill to create or modify a Go service project and/or a separate Kustomize project. Keep generated projects generic: do not assume any company-specific namespace, private Git host, private module, or internal platform dependency unless the user explicitly supplies it.

## Start Here

Determine the requested scope:

- `code`: create or update only the Go service repository.
- `kustomize`: create or update only the Kustomize repository.
- `both`: create or update separate code and Kustomize repositories.

Determine the service archetype:

- `core`: domain/business HTTP API with optional DB/Redis.
- `orch`: orchestration HTTP API that calls multiple downstream services.
- `adaptor`: HTTP API wrapping an external system, often with auth/token caching.
- `consumer`: Kafka/message consumer with health/readiness HTTP endpoints.
- `batch`: one-shot scheduled job intended for Kubernetes CronJob.

If the user has not supplied enough detail, ask only for missing values that affect file names or architecture: service name, module path, scope, archetype, endpoints or topic/schedule, dependencies, target environments, and timezone. Use an explicit schedule timezone when supplied. If a schedule is ambiguous, confirm the timezone before choosing it. For local examples use `Asia/Bangkok`.

## Version Rules

For new Go or Alpine version pins or a requested version refresh, read [version-policy.md](references/version-policy.md) and run this skill's bundled `scripts/resolve_versions.py`.

Never write floating `latest` tags into committed Dockerfiles, `go.mod`, Kustomize images, or Kubernetes manifests. Resolve and pin the newest stable official version available at generation time. Prefer small images: use Alpine-based runtime images first when compatible with the service.

## Reference Loading

Load only the reference files needed for the task:

- Read [usage-guide.md](references/usage-guide.md) when the user asks how to use the skill or wants examples.
- Read [archetypes.md](references/archetypes.md) when choosing package layout or layer-specific behavior.
- Read [code-patterns.md](references/code-patterns.md) when creating or editing Go code.
- Read [kustomize-patterns.md](references/kustomize-patterns.md) when creating or editing Kustomize manifests.
- Read [version-policy.md](references/version-policy.md) when generating `go.mod`, Dockerfiles, or container image tags.

## Workflow

1. Inspect the target workspace and identify whether code, kustomize, or both already exist.
2. Confirm the service spec from user input and local context.
3. Apply the version rules to new pins. Preserve existing project constraints during unrelated edits. For Kustomize-only changes, verify the application image tag from the project or user.
4. Generate the smallest useful project surface for the selected scope and archetype.
5. Keep code and Kustomize repos separable. Do not require one side unless the user requested both.
6. Add tests or test scaffolding proportional to generated behavior.
7. Run formatting and validation that are available locally.

## Output Expectations

For code projects, produce a buildable Go module with:

- `app/cmd/main.go`
- `app/internal/config`
- `app/internal/handler`
- `app/internal/service`
- `app/internal/repository` when external storage or downstream systems exist
- `app/internal/model`
- `config/config.yaml`
- `config/secret.env` with placeholders only
- `Dockerfile`, `Makefile`, `.gitignore`, and optional `.gitlab-ci.yml` when requested

For Kustomize projects, produce:

- `base/kustomization.yaml`
- `base/configs/config.env`
- `base/configs/config.yaml`
- `base/secrets/secret.env`
- `base/resources/deployment.yaml` and `service.yaml` for long-running services
- `base/resources/cronjob.yaml` for batch services
- `overlays/sit`, `overlays/uat`, and `overlays/prd` unless the user requests different environments
- `overlays/*/patches/set_resources.yaml`

Use production-safe secret behavior:

- Keep all tracked secret examples inert in every environment, including SIT and UAT. Use placeholders or secret references and inject actual values outside Git.
- Avoid printing rendered Secrets in validation logs. Never publish placeholder-only manifests as ready for deployment.
- Never copy secrets from example repositories into new output.

## Validation

Prefer these checks when available:

```bash
gofmt -w ./app
go mod tidy
go test ./...
docker build .
kustomize build overlays/sit >/dev/null
kustomize build overlays/uat >/dev/null
kustomize build overlays/prd >/dev/null
```

If a command cannot run because dependencies, network, credentials, or tools are unavailable, state the blocker and still inspect generated files for structural consistency.
