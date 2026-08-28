# Human checklist — release a device for the internal CA

Every device that will open the site must trust the edge's internal certificate
authority root once. Export the root from a running stack:

```bash
docker compose -f deploy/compose.yaml cp \
  caddy:/data/caddy/pki/authorities/local/root.crt ./emotions-diary-root.crt
```

Transfer that file to the device. Then follow the row for that device.

The second iOS step is mandatory. Installing the profile without it is a fail.

---

## Item 1 — Desktop (Windows, macOS or Linux)

- **Where:** the desktop that should access `https://<access address>/`.
- **Action:** install the root as a trusted certificate authority, following
  `deploy/README.md` section 6 for that operating system.
- **Expected:** `https://<access address>/` opens with no “not trusted” /
  “certificate warning” interstitial.
- **Fail if:** the warning remains after install, or the file was added as a
  personal certificate instead of a CA root.

## Item 2 — Android

- **Where:** an Android phone or tablet on the same network.
- **Action:** Settings → Security → Encryption & credentials → Install a
  certificate → CA certificate (wording varies by vendor). Accept the warning
  and pick the exported file. Then open `https://<access address>/`.
- **Expected:** the site loads with no certificate warning.
- **Fail if:** the browser still warns, or a user certificate was installed
  instead of a CA certificate.

## Item 3 — iPhone / iPad (two steps)

- **Where:** an iPhone or iPad on the same network.
- **Action:**
  1. Open the file and install the configuration profile
     (Settings → Profile Downloaded → Install).
  2. Settings → General → About → Certificate Trust Settings, and enable the
     certificate. **Step 2 is not optional.**
- **Expected:** `https://<access address>/` opens with no certificate warning.
- **Fail if:** only step 1 was done; or step 2 is on and the warning remains.
