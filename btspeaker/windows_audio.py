"""Reads and switches the Windows default audio output."""
import sys
import warnings

# Multithreaded COM: the main thread runs asyncio, not a window message loop.
# Must be set before comtypes is imported.
sys.coinit_flags = 0

from comtypes import COMError  # noqa: E402
from pycaw.constants import DEVICE_STATE, EDataFlow, ERole  # noqa: E402
from pycaw.pycaw import AudioUtilities  # noqa: E402

from .routing import Output, detect_bus  # noqa: E402

FORM_FACTOR = "{1DA5D803-D492-4EDD-8C23-E0C0FFEE7F0E} 0"
BUS = "{A45C254E-DF1C-4EFD-8020-67D146A850E0} 24"


def to_output(device):
    props = {k.upper(): v for k, v in device.properties.items()}
    return Output(device.id, device.FriendlyName or "Unknown output",
                  props.get(FORM_FACTOR, -1),
                  detect_bus(props.get(BUS) or "", props.values()))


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
