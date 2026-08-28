# Human checklist — restart without losing trust

The internal CA root lives in the named volume `caddy_data`. Restarting the
stack without removing volumes must keep that root, so a device already
released does not repeat the procedure.

Do **not** pass `-v` / `--volumes` to `docker compose down`.

Requires: a device already released (`QA-DEVICE-RELEASE.md`) that can open
`https://<access address>/` from the local network (`QA-LAN-ACCESS.md`).

---

## Item 1 — Stop and start without deleting volumes

- **Where:** the host, repository root.
- **Action:**

```bash
docker compose -f deploy/compose.yaml down
docker compose -f deploy/compose.yaml up -d
docker compose -f deploy/compose.yaml ps
```

- **Expected:** all four services report `healthy`. No volume prune, no
  `down -v`.
- **Fail if:** volumes were removed, or a service never becomes healthy.

## Item 2 — Previously released device still trusts the site

- **Where:** the same second device used before the restart, without
  reinstalling the certificate.
- **Action:** open `https://<access address>/` again.
- **Expected:** the site loads with no new certificate warning and no extra
  install step.
- **Fail if:** the browser warns as if the CA were new, or the operator had
  to repeat `QA-DEVICE-RELEASE.md`.

## Item 3 — Removing the edge volume is a known break

- **Where:** documentation only unless a deliberate reset is intended.
- **Action:** confirm the operator knows that deleting `caddy_data` mints a
  new CA root and forces **every** device to install the certificate again
  (`deploy/README.md` section 7).
- **Expected:** that warning is understood; this checklist is not used after
  a volume wipe.
- **Fail if:** volumes were removed “to start clean” and the surprise
  reinstall is treated as a product defect rather than the documented cost.
