# Operator walkthrough of the documented start path

This records following `deploy/README.md` (and the root README pointer) as a
new operator, without assuming prior knowledge. Secret values are not recorded.

## Steps that are complete and unambiguous

| README section | Followed | Result |
| :--- | :--- | :--- |
| 2.1 Copy `.env.example` → `deploy/.env` and set the access address | Yes (file already present) | `prepare-host.sh` refuses to run without it — the error names the file |
| 2.2 `./deploy/scripts/prepare-host.sh` | Yes (idempotent re-run) | Creates owner-only secrets directory and database data path; existing secrets left untouched; values not printed |
| 3 `docker compose -f deploy/compose.yaml up -d --build` | Yes, from a stopped stack | All four services became `healthy` without a restart loop; migrations run on application start |
| 3 `ps`, logs, `down` without `-v` | Yes | Documented. `down -v` is correctly warned against |
| 4 What the stack exposes | Yes | Only the edge publishes 80/443; PostgreSQL, Redis and the application are internal |
| 6 Device release, including iOS step 2 | Read | Procedure covers desktop, Android and iPhone; Certificate Trust Settings is explicit |
| 7 Never remove the edge volume | Read | Matches the persistence check: CA fingerprint unchanged across `down`/`up` |
| 8 Address change in `deploy/.env` then `up -d --build` | Yes | The single value feeds the edge certificate SAN, `ALLOWED_HOSTS`, CSRF origins and `Secure` cookies |
| 9 Rotate a secret, restart the service | Yes (`secret_key`) | New file content is used after restart; overwrite in place (do not replace the inode — Docker Desktop bind-mounts the original file) |
| 11 Providers off by default | Yes | Stack is healthy with no Whisper/LLM process and no GPU in Compose |
| Quality gate | Yes | `./deploy/scripts/ci-local.sh` stays green and does not invoke Docker |

## Host prerequisites (section 1) — cannot be closed from this walkthrough

Sections 1.1–1.4 require the Windows host: mirrored WSL2, private network,
inbound rule restricted to the edge, and a second device. Those are the
pre-start gates on the task list, not compose defects.

From this host, TCP to the *configured access address* on ports 80 and 443 was
**refused**, while the edge is published on `0.0.0.0:80` and `0.0.0.0:443` and
answers on loopback with the configured `Host` / SNI. That is the silent
failure the README already describes: a working host-side check does not prove
LAN access.

Human checklists for the part that cannot be automated:

- `deploy/tests/QA-LAN-ACCESS.md`
- `deploy/tests/QA-DEVICE-RELEASE.md`
- `deploy/tests/QA-RESTART-TRUST.md`

## Gaps and ambiguities

1. **Root README, quality-gates section.** After a correct “Running the
   application” section, a leftover sentence still says the product Compose
   stack is not implemented yet. A new operator who reads only that paragraph
   will think there is no stack. The operational source of truth is
   `deploy/README.md`.
2. **Section 9 (database password).** Rotating `db_password` after the first
   initialisation also needs `ALTER ROLE`. That is documented. Rotating
   `secret_key` is the simple case and is enough to prove “replace the file,
   restart, no code change”.
3. **Compose health vs `/health/`.** Stopping PostgreSQL makes `/health/`
   return `degraded` immediately. The container Health column can lag by one
   probe interval (15s). Operators should trust the HTTP body, not only
   `docker compose ps`.
4. **Missing secrets.** Compose prints `secret file … does not exist` and the
   application exits with `Missing required secret 'secret_key'` naming the
   path `/run/secrets/secret_key`, not the value. Pointable. Docker Desktop
   may create an empty directory at a missing secret path; restore the file
   and recreate the service rather than `mv` over that path.

No other missing start/stop/verify step was found in `deploy/README.md`.
