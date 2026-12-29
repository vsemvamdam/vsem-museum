"""Install and maintain local VSEM MUSEUM on Windows."""
import sys

sys.dont_write_bytecode = True

from tools.capture import active
from trio_installer import main


def run(argv=None, **services):
    services.setdefault("active", active)
    return main("museum", argv, **services)


if __name__ == "__main__":
    raise SystemExit(run())
