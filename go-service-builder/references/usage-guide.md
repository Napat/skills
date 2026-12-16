# Go Service Builder

Use `go-service-builder` when creating new Go service projects or matching Kustomize deployment projects. The skill supports code-only, kustomize-only, and combined generation.

[Prompts](#quick-prompts) · [Inputs](#information-to-provide) · [Go layout](#generated-code-shape) · [Kustomize layout](#generated-kustomize-shape) · [Versions](#version-behavior) · [Validation](#validation) · [Follow-ups](#follow-up-prompts)

## Capabilities

Use the skill to create or update:

- Go service repositories.
- Kustomize deployment repositories.
- Code-only, Kustomize-only, or combined code plus Kustomize work.
- HTTP API services, orchestration services, adaptor services, Kafka/message consumers, and scheduled batch jobs.

The skill is generic. It does not assume a private Git host, company-specific package, internal standard library, or private container registry unless you explicitly provide one.

## Prerequisites

Install these tools before using all validation paths:

- An agent with filesystem and shell access.
- Git.
- Python 3.10 or newer.
- Go, if you want to build or test generated Go services.
- Docker, if you want to build generated Dockerfiles.
- Kustomize, if you want to validate generated Kubernetes manifests.

The bundled version resolver uses only Python standard library modules.

## Quick Prompts

Create code only:

```text
Use go-service-builder to create a code-only Go core service named payment-quote. Module path is github.com/acme/payment-quote. It has POST /payment-quote/api/v1/create-quote and uses Redis.
```

Create Kustomize only:

```text
Use go-service-builder to create kustomize-only manifests for a consumer service named transaction-history-consumer. It exposes /health and /ready on port 80 and consumes Kafka topic transaction.history.v1. Environments are sit, uat, prd.
```

Create both:

```text
Use go-service-builder to create both code and kustomize repos for an adaptor service named adaptor-bank-transfer. Module path is github.com/acme/adaptor-bank-transfer. It exposes POST /adaptor-bank-transfer/api/v1/transfer, calls an external bank API, caches access tokens in Redis, and targets sit/uat/prd.
```

Create a batch:

```text
Use go-service-builder to create a batch job named batch-daily-settlement. Module path is github.com/acme/batch-daily-settlement. It runs every day at 17:01 Asia/Bangkok, reads MySQL, writes a report, and deploys as a CronJob.
```

For an existing batch image, ask for the deployment files alone.

```text
ใช้ $go-service-builder สร้างเฉพาะ Kustomize สำหรับ order-totals รันทุกวัน 17:01 เวลา Asia/Bangkok
ใช้ image ตัวอย่าง registry.example.com/order-totals:1.2.0 ขอ base และ overlay uat
ตรวจผลด้วย kustomize build โดยไม่ deploy
```

Expect a [CronJob](kustomize-patterns.md#cronjob) with `spec.schedule` set to `1 17 * * *` and `spec.timeZone` set to `Asia/Bangkok`. Check both the base and the UAT overlay. This scope needs no new Go files.

## Key Behavior

- Pin Go, Alpine, and Docker image versions instead of using `latest`.
- Use Alpine-based images by default.
- Use port `80` consistently across app, Docker, Kustomize, Service, and probes.
- Honor the selected IANA timezone in the CronJob schedule. Confirm ambiguous schedules.
- Use Kustomize `patches`, not deprecated `patchesStrategicMerge`.
- Keep secrets as placeholders in every environment.

## Information To Provide

Provide these values for best results:

- Service name in kebab-case, such as `core-order-detail`.
- Scope: `code`, `kustomize`, or `both`.
- Archetype: `core`, `orch`, `adaptor`, `consumer`, or `batch`.
- Module path for code generation, such as `github.com/org/service-name`.
- Runtime dependencies: MySQL/Postgres/Redis/Kafka/external HTTP/SFTP/etc.
- HTTP routes, Kafka topics, or batch schedule.
- Target environments, usually `sit`, `uat`, `prd`.
- Schedule timezone. Use the supplied IANA name. Ask if the time is ambiguous. Local examples use `Asia/Bangkok`.
- Container registry path if Kustomize should reference a real registry.
- Whether `.gitlab-ci.yml` or another CI file should be generated.

## Generated Code Shape

Code projects use:

```text
app/
  cmd/main.go
  internal/
    config/
    handler/
    model/
    repository/
    service/
config/
  config.yaml
  secret.env
Dockerfile
Makefile
go.mod
```

Long-running HTTP services expose `/health`; add `/ready` unless the user requests otherwise. Consumers also expose health/readiness for Kubernetes probes. Batch jobs are one-shot programs and should exit success/failure.

## Generated Kustomize Shape

Kustomize projects use separate base and overlays:

```text
base/
  configs/config.env
  configs/config.yaml
  secrets/secret.env
  resources/deployment.yaml
  resources/service.yaml
  kustomization.yaml
overlays/
  sit/
  uat/
  prd/
```

Batch projects replace `deployment.yaml` and `service.yaml` with `cronjob.yaml` unless the user wants a service too.

## Version Behavior

Follow the [version policy](version-policy.md) for new Go or Alpine pins and requested updates. Preserve project constraints during unrelated edits. For manifests using an existing application image, verify its tag with the project or user. Skip toolchain resolution for this case.

## Validation

For maintainers with a checkout of Napat/skills, run the package check from the repository root. A standalone installation can skip this step.

```bash
python3 scripts/validate_skill.py go-service-builder
```

To resolve new pins, run the bundled helper from the installed skill folder. It contacts the official version and image sources.

```bash
python3 scripts/resolve_versions.py
```

Expected output is JSON similar to:

```json
{
  "go": {
    "module_go": "1.xx",
    "version": "1.xx.x"
  },
  "images": {
    "builder": {
      "image": "golang:1.xx.x-alpine3.xx"
    },
    "runtime": {
      "image": "alpine:3.xx"
    }
  }
}
```

The exact versions change over time because the script checks official sources.

## Secret Behavior

Production secrets must be placeholders. Good examples:

```dotenv
SECRET_DATABASE_HOST=DATABASE_PROD_HOST
SECRET_DATABASE_PASSWORD=DATABASE_PROD_PASSWORD
SECRET_KAFKA_TLS_CERT=KAFKA_PROD_TLS_CERT
```

SIT and UAT use placeholders too. Inject real values separately at deployment. Never include private values in generated examples or print the rendered Secrets.

## Follow-Up Prompts

Useful follow-up requests:

```text
Add a repository and sqlmock test for the MySQL insert path.
```

```text
Generate kustomize overlays only for this existing Go service.
```

```text
Update the Dockerfile to the current official pinned Go and Alpine versions.
```

```text
Add Kafka consumer config and a handler test.
```
