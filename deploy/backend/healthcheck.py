"""Container health probe for the application service.

Requests the application's own health route over the loopback interface. The
configured access address is sent as the Host header, because the application
only accepts the address it was configured with.
"""

from __future__ import annotations

import os
import sys
import urllib.error
import urllib.request

URL = "http://127.0.0.1:8000/health/"
TIMEOUT_SECONDS = 5


def main() -> int:
    host = os.environ.get("EMOTIONS_DIARY_ACCESS_HOST", "").strip()
    if not host:
        print("EMOTIONS_DIARY_ACCESS_HOST is not set", file=sys.stderr)
        return 1

    request = urllib.request.Request(URL, headers={"Host": host})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return 0 if response.status == 200 else 1
    except (urllib.error.URLError, OSError) as exc:
        print(f"health route unreachable: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
