"""Checks whether this PC can work as a Bluetooth speaker."""
import ctypes
import platform
import sys
from ctypes import wintypes

MIN_BUILD = 19041  # Windows 10 version 2004


def windows_problem(build=None):
    """Return why this Windows version can't be used, or None if it can."""
    build = sys.getwindowsversion().build if build is None else build
    if build < MIN_BUILD:
        return ("Windows 10 version 2004 (build 19041) or later is needed; "
                f"this PC has build {build}.")
    return None


def bluetooth_on():
    """True if there is a Bluetooth adapter and it is switched on."""
    try:
        api = ctypes.WinDLL("bthprops.cpl")
    except OSError:
        return False  # Bluetooth support isn't installed
    kernel32 = ctypes.WinDLL("kernel32")
    api.BluetoothFindFirstRadio.restype = wintypes.HANDLE
    api.BluetoothFindRadioClose.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    size, radio = wintypes.DWORD(4), wintypes.HANDLE()
    search = api.BluetoothFindFirstRadio(ctypes.byref(size), ctypes.byref(radio))
    if not search:
        return False
    kernel32.CloseHandle(radio)
    api.BluetoothFindRadioClose(search)
    return True


def describe():
    return f"Windows build {sys.getwindowsversion().build}, {platform.machine()}"
