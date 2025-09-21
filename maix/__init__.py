from .version import __version__

# import all _maix module's members to maix, e.g. maix._maix.err -> maix.err
from ._maix.peripheral.key import add_default_listener
from ._maix.comm import add_default_comm_listener
from .__signal_handle__ import register_signal_handle
from ._maix.util import register_atexit, init_before_main
from . import __maix_time__
from . import _maix
import os

del __maix_time__ # update time module then delete

init_before_main()

register_signal_handle()
del register_signal_handle

register_atexit()
del register_atexit

add_default_listener()
del add_default_listener

def _should_enable_default_comm():
    # Allow users to force-disable on unsupported boards (e.g., LicheeRV Nano)
    env_disable = os.environ.get("MAIXPY_DISABLE_COMM", "").lower()
    if env_disable in ("1", "true", "yes", "on"):  # explicit opt-out
        return False
    # Best-effort auto-detection to avoid running MaixCAM-specific pinmux on other boards
    try:
        with open("/proc/device-tree/model", "rb") as f:
            model = f.read().decode(errors="ignore")
            if ("Lichee" in model and ("RV" in model or "Nano" in model)) or ("LicheeRV" in model):
                return False
            if "MaixCAM" in model or "MaixCam" in model:
                return True
    except Exception:
        pass
    # Default to enabled to preserve behavior on MaixCAM; users can export MAIXPY_DISABLE_COMM=1 to disable
    return True

if _should_enable_default_comm():
    add_default_comm_listener()
else:
    # Do not import or start MaixVision UART/pinmap auto-config on non-MaixCAM platforms
    pass
del add_default_comm_listener

import inspect

new_members = {}
members = inspect.getmembers(_maix)
for m in members:
    if m[0].startswith("__"):
        continue
    new_members["maix." + m[0]] = m

members = inspect.getmembers(_maix.peripheral)
for m in members:
    if m[0].startswith("__"):
        continue
    new_members["maix." + m[0]] = m

# clear all temp vars
del m, members, inspect

__all__ = []

import sys
for k, v in new_members.items():
    sys.modules[k] = v[1]
    __all__.append(v[0])

del k, v, new_members, sys


from ._maix import *
from ._maix.peripheral import *
