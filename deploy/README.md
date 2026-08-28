# Deploy

Single-host deployment stack and the local quality gate.

| Path | Purpose |
| :--- | :--- |
| `compose.yaml` | The deployment stack: HTTPS edge, application, database, broker |
| `caddy/` | Edge configuration and image (terminates TLS, serves the frontend) |
| `backend/` | Application image, start-up and container health probe |
| `postgres/init/` | First-initialisation script that creates the application role |
| `config/defaults.example.yaml` | Non-secret deployment seed, as an example |
| `.env.example` | Non-secret configuration consumed by the stack, as an example |
| `scripts/prepare-host.sh` | Creates host directories and secret files |
| `scripts/ci-local.sh` | Local quality gate (lint + unit tests) |
| `scripts/ci-e2e.sh` | Playwright Chromium smoke |
| `scripts/hooks/`, `scripts/install-git-hooks.sh` | Optional pre-commit checks |

The quality gate does not require Docker. The stack below does.

---

## 1. Host prerequisites

Without these the stack starts and stays **unreachable from the network**. A
working `localhost` does not prove otherwise.

### 1.1 Docker under WSL2 must use mirrored networking

In NAT mode the distribution gets its own isolated address and published ports
never reach the local network. Create `C:\Users\<user>\.wslconfig`:

```ini
[wsl2]
networkingMode=mirrored
hostAddressLoopback=true
```

Then restart WSL (`wsl --shutdown`) and confirm the interface carries the host
address on the local network:

```bash
ip -4 -o addr show | grep -v ' lo '
```

### 1.2 The network must be classified as private

On Windows, a connection classified as public keeps inbound traffic blocked
regardless of the rule below.

### 1.3 An inbound firewall rule restricted to the edge

Allow only the edge ports (443, and 80 for the redirect), only on the private
profile. Never open the host broadly. Example, in an elevated PowerShell:

```powershell
New-NetFirewallRule -DisplayName "Emotions Diary edge" `
  -Direction Inbound -Action Allow -Protocol TCP `
  -LocalPort 443,80 -Profile Private
```

### 1.4 A second device on the same network

Acceptance of the deployment is a response obtained from another device at the
host address. See section 5.

---

## 2. Configure

### 2.1 Non-secret configuration

```bash
cp deploy/.env.example deploy/.env
```

Edit it. The important entry is the **access address**: the address other
devices on the network reach this host at. It is the single source that feeds
the edge certificate, the application's allowed hosts, its CSRF trusted
origins and its `Secure` cookies. Do not put `localhost` there.

`deploy/.env` is never versioned.

`config/defaults.example.yaml` is a separate, non-secret deployment seed
(locale, timezone, provider endpoint placeholders). Copy it to
`config/defaults.yaml` if you want a local record of those values. Making the
database the source of truth for operational configuration is later work.

### 2.2 Secrets and host directories

Secrets are files outside this repository. Nothing secret is ever versioned,
and no secret is ever passed as an environment value.

```bash
./deploy/scripts/prepare-host.sh
```

That script is idempotent. It creates the secrets directory (owner-only), the
database data directory, and generates any missing secret:

| Secret file | Used by |
| :--- | :--- |
| `secret_key` | Application signing key |
| `db_password` | Application database role |
| `db_superuser_password` | Database superuser |

Secret values are generated locally and never printed. To supply your own,
write the file yourself before running the script; existing files are left
untouched.

The **encryption key of an encrypted volume is not one of these**. It belongs
to the operating system and the operator, and is managed neither by the
application nor by this composition.

---

## 3. Start

```bash
docker compose -f deploy/compose.yaml up -d --build
```

Database migrations run automatically at every application start and are
idempotent, so a fresh host and an existing installation follow the same path.
To run them by hand:

```bash
docker compose -f deploy/compose.yaml exec backend python manage.py migrate
```

Check that everything converged:

```bash
docker compose -f deploy/compose.yaml ps
```

All four services report `healthy`. The application is only considered ready
after the database is healthy; convergence needs no manual step.

Logs:

```bash
docker compose -f deploy/compose.yaml logs -f
docker compose -f deploy/compose.yaml logs backend
```

Stop, keeping all data:

```bash
docker compose -f deploy/compose.yaml down
```

> Do not pass `-v` / `--volumes`. That destroys the database **and** the
> internal certificate authority root — see section 7.

---

## 4. What the stack exposes

| Service | Published | Reachable from |
| :--- | :--- | :--- |
| Edge (Caddy) | 443, 80 | The local network |
| Application | nothing | The internal network only |
| PostgreSQL | nothing | The internal network only |
| Redis | nothing | The internal network only |

The application reaches the database and the broker by service name on an
internal network that is not routable from the local network. Two networks are
declared: the internal one has no route out at all, so the database and the
broker have no outbound connectivity, while the edge and the application also
sit on an outbound network — the edge to publish its ports, the application to
reach a provider running on the host. Being on that network publishes nothing:
the application stays unreachable from the local network.

TLS is terminated at the edge with Caddy's **internal certificate authority**:
no domain, no DNS provider credential and no internet access are involved.
TLS 1.3 is preferred, TLS 1.2 accepted for compatibility. Plain HTTP only
redirects to HTTPS.

Routes through the edge:

| Route | Serves |
| :--- | :--- |
| `/health/` | Infrastructure health check, inert for an anonymous visitor |
| `/admin/` | Django administration |
| everything else | The built frontend |

Administration assets are not served yet: no product interface exists at this
stage, so `/admin/` responds without its stylesheets.

---

## 5. Verify access — from another device

This is the only verification that counts. A successful `localhost` cannot
detect a blocked firewall or WSL2 in NAT mode.

1. Release the device once, following section 6.
2. From that device, open `https://<access address>`.
3. The frontend loads with no certificate warning.
4. Open `https://<access address>/health/`. It answers:

```json
{"status": "ok", "checks": {"database": "ok", "broker": "ok"}}
```

If it works on the host but not from the other device, revisit section 1
before anything else: mirrored networking, private network classification,
inbound rule.

---

## 6. Release a device for the internal certificate authority

Every device trusts the certificate authority root once. Export it:

```bash
docker compose -f deploy/compose.yaml cp \
  caddy:/data/caddy/pki/authorities/local/root.crt ./emotions-diary-root.crt
```

Transfer that file to the device, then:

**Windows.** Double-click the file, *Install Certificate*, *Local Machine*,
*Place all certificates in the following store*, *Trusted Root Certification
Authorities*.

**macOS.** Open it in Keychain Access, add it to the *System* keychain, then
open the entry and set *Trust* → *When using this certificate* to *Always
Trust*.

**Linux.** Copy to `/usr/local/share/ca-certificates/emotions-diary-root.crt`
and run `sudo update-ca-certificates`. Firefox and Chrome keep their own
stores and may need the certificate imported in the browser as well.

**Android.** Settings → Security → Encryption & credentials → Install a
certificate → CA certificate, accept the warning, pick the file. The exact
path varies between vendors and versions; searching the settings for
"certificate" is the reliable route.

**iPhone / iPad.** Two steps, and **the second one is not optional**:

1. Open the file and install the configuration profile: Settings → Profile
   Downloaded → Install.
2. Enable it as a root: Settings → General → About → Certificate Trust
   Settings, and switch the certificate on.

Installing the profile without step 2 is not enough — the browser keeps
rejecting the site.

---

## 7. Never remove the edge volume

The certificate authority root lives in the edge's `caddy_data` volume. If that
volume is removed, a new root is generated and **every released device has to
install the certificate again**. Restarting the stack without removing volumes
keeps the root, so a device already released keeps working with no warning and
no repeated procedure.

---

## 8. When the host address changes

The address is assigned by DHCP and may be reassigned. The certificate
authority root survives it: the edge issues a new certificate on its own and no
device repeats the release procedure.

1. Find the current address on the host:

```bash
ip -4 -o addr show | grep -v ' lo '
```

2. Change it in **one** place, `deploy/.env`:

```ini
EMOTIONS_DIARY_ACCESS_HOST=<new address>
```

That single value feeds the edge certificate, the allowed hosts, the CSRF
trusted origins and the `Secure` cookies.

3. Apply it:

```bash
docker compose -f deploy/compose.yaml up -d --build
```

4. Validate from a **second device** at the new address, as in section 5.
   Do not validate on `localhost`.

---

## 9. Rotate a secret

Replace the file content in the secrets directory and restart the affected
service. No source change is involved.

```bash
docker compose -f deploy/compose.yaml restart backend
```

Changing the application database password after the first initialisation also
needs the role updated, because the initialisation script only runs on an empty
data directory:

```bash
docker compose -f deploy/compose.yaml exec postgres \
  psql -U postgres -c "ALTER ROLE emotions_diary PASSWORD 'read from the file'"
```

---

## 10. Database data location

The database volume is backed by the host path in
`EMOTIONS_DIARY_POSTGRES_DATA_PATH`. Point it at an unlocked encrypted mount
when at-rest encryption is in place; the composition does not change for that.
The cluster lives in a subdirectory the service creates itself, so
initialisation never has to change permissions on the mount point.

If the database fails to start with a permission error on its data directory,
set `EMOTIONS_DIARY_POSTGRES_USER_ID` to the owner of that path;
`prepare-host.sh` reports the current owner.

---

## 11. Transcription and language model providers

These services are expected to run **on the host**, outside the composition,
where they can use the GPU directly. The stack requires no GPU and starts
healthy with no provider running at all.

The application holds two runtime-neutral endpoints as configuration only. No
client, contract or call exists yet.

```ini
EMOTIONS_DIARY_TRANSCRIPTION_ENDPOINT=http://host.docker.internal:9000
EMOTIONS_DIARY_LLM_ENDPOINT=http://host.docker.internal:8080
```

`host.docker.internal` is the declared path from a container to the host.

Keep these endpoints on loopback or another restricted local channel. If the
traffic crosses a host boundary, TLS is mandatory. Never publish them to the
local network.

To run a provider in a container instead, add a service on the `internal`
network and point the endpoint at it; `compose.yaml` documents the slot. It is
absent by default on purpose.

---

## 12. Predictable failures

| Symptom | Cause and fix |
| :--- | :--- |
| `set the access address in deploy/.env` | `deploy/.env` missing or incomplete. Copy `.env.example` and fill it in. |
| Application exits reporting a missing secret | The secret file is absent or empty. Run `prepare-host.sh`, or create the file yourself. |
| Database restarting, permission error on the data directory | See section 10. |
| Works on the host, unreachable from other devices | Host prerequisites in section 1. |
| Browser warns the site is not trusted | The device has not been released, or on iOS step 2 of section 6 is missing. |
| Every device suddenly distrusts the site | The `caddy_data` volume was removed. Release the devices again — section 7. |
| Health check reports `degraded` | A dependency is down. Check `docker compose ps` and the logs of the affected service. |

Secret values never appear in logs, tracebacks or responses. If one ever does,
treat it as a defect.

---

## Quality gate (no Docker required)

```bash
./deploy/scripts/ci-local.sh            # obligatory gate: lint + unit tests
./deploy/scripts/ci-local.sh --with-e2e # gate plus the Playwright smoke
./deploy/scripts/install-git-hooks.sh   # optional pre-commit hook
```

GitHub Actions under `.github/workflows/` mirror these scripts. The local gate
is authoritative; remote runner success is not required. See the root
`README.md` for merge policy.
