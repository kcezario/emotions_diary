# Human checklist — LAN access

This is the verification that counts. A green result on the host, including
anything done through `localhost` or `127.0.0.1`, does **not** prove the
deployment.

Requires: host prerequisites (mirrored WSL2, private network, inbound rule
restricted to the edge ports), the stack running, and the device released
(see `QA-DEVICE-RELEASE.md`).

Use the access address configured in `deploy/.env` (`EMOTIONS_DIARY_ACCESS_HOST`).
Do not substitute `localhost`.

---

## Item 1 — Frontend from a second device

- **Where:** a second device on the same local network (phone or another
  computer). Not the host that runs the stack.
- **Action:** open `https://<access address>/` in the browser.
- **Expected:** the placeholder frontend loads (heading **Emotions Diary**).
  No certificate warning after the device has been released.
- **Fail if:** the page does not load; the browser warns that the site is not
  trusted after a correct release; or the check was done on the host /
  `localhost` instead.

## Item 2 — Backend health on the same origin

- **Where:** the same second device, same browser origin.
- **Action:** open `https://<access address>/health/`.
- **Expected:** JSON of the form
  `{"status":"ok","checks":{"database":"ok","broker":"ok"}}` with no traceback,
  SQL, filesystem path or diary content.
- **Fail if:** the route is unreachable, the payload is not `ok`, the payload
  contains private details, or the check used a different host than item 1.

## Item 3 — Host-only success is not acceptance

- **Where:** compare the second-device result with any check made on the host.
- **Action:** if the host can reach the stack (for example through loopback)
  but the second device cannot, stop and review host prerequisites: mirrored
  networking, private network classification, inbound firewall rule for ports
  443 and 80 only.
- **Expected:** the second device succeeds. Host-only success is recorded as
  **not proven**.
- **Fail if:** only the host succeeds and that is treated as a pass.
