# Bootstrap the first super_admin account

Use this procedure once per deployment. **Never** commit real credentials to the
repository.

## Prerequisites

- Database migrations applied (`python manage.py migrate`)
- Deployment secrets and settings configured (see `backend/README.md`)

## Option A — management command (recommended)

From the backend container or local virtualenv:

```bash
cd backend
uv run python manage.py bootstrap_super_admin \
  --username <admin-username> \
  --email <admin-email@example.com>
```

The command prompts for a password interactively. For automation, set
`BOOTSTRAP_PASSWORD` in the environment and pass `--no-input`:

```bash
BOOTSTRAP_PASSWORD='<strong-random-password>' \
uv run python manage.py bootstrap_super_admin \
  --username <admin-username> \
  --email <admin-email@example.com> \
  --no-input
```

The account is created with:

- `functional_role = super_admin`
- Django Admin access (`is_staff` / `is_superuser`)
- Provisioned preferences and historical-editing policy defaults

The command refuses to run if a `super_admin` already exists.

## Option B — Django Admin after manual shell creation

If you already have shell access with database write permissions:

```bash
cd backend
uv run python manage.py shell
```

```python
from apps.identity.models import User

User.objects.create_superuser(
    username="your_username",
    email="you@example.com",
    password="choose-a-strong-password",
)
```

## After bootstrap

1. Open the SPA at the configured HTTPS access address.
2. Log in with **username** + password (not email).
3. Use Django Admin at `/admin/` for further account provisioning.

Rotate the bootstrap password if it was generated for a one-time setup step.
