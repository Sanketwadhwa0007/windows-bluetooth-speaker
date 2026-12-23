"""Reads and switches the Windows default audio output."""
import sys
import warnings

# Multithreaded COM: the main thread runs asyncio, not a window message loop.
# Must be set before comtypes is imported.
sys.coinit_flags = 0

from comtypes import COMError  # noqa: E402
from pycaw.constants import DEVICE_STATE, EDataFlow, ERole  # noqa: E402
from pycaw.pycaw import AudioUtilities  # noqa: E402

from .routing import Output, bus_from_path  # noqa: E402

FORM_FACTOR = "{1DA5D803-D492-4EDD-8C23-E0C0FFEE7F0E} 0"
DEVICE_PATH = "{B3F8FA53-0004-438E-9003-51A46E139BFC} 2"
# Drivers such as Intel Smart Sound make Bluetooth outputs look built in. This
# property then holds the path of the real Bluetooth device.
BLUETOOTH_PATH = "{B3F8FA53-0004-438E-9003-51A46E139BFC} 39"


def to_output(device):
    props = {k.upper(): v for k, v in device.properties.items()}
    path = props.get(BLUETOOTH_PATH) or props.get(DEVICE_PATH) or ""
    return Output(device.id, device.FriendlyName or "Unknown output",
                  props.get(FORM_FACTOR, -1), bus_from_path(path))


class WindowsAudio:
    def active_outputs(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # pycaw warns on unreadable properties
            devices = AudioUtilities.GetAllDevices(
                data_flow=EDataFlow.eRender.value,
                device_state=DEVICE_STATE.ACTIVE.value)
        return [to_output(device) for device in devices]

    def default_id(self):
        try:
            return AudioUtilities.GetDeviceEnumerator().GetDefaultAudioEndpoint(
                EDataFlow.eRender.value, ERole.eMultimedia.value).GetId()
        except COMError:
            return None  # no output at all

    def set_default(self, device_id):
        # The "communications" role is left alone, so calls are unaffected.
        AudioUtilities.SetDefaultDevice(device_id, [ERole.eConsole, ERole.eMultimedia])
