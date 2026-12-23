"""Accepts Bluetooth audio (A2DP) from paired phones."""
import asyncio

from winrt.windows.devices.enumeration import DeviceInformation
from winrt.windows.media.audio import (
    AudioPlaybackConnection, AudioPlaybackConnectionOpenResultStatus as OpenStatus,
    AudioPlaybackConnectionState as State)


async def paired_phones():
    """Return {device id: name} for paired devices that can send audio."""
    found = await DeviceInformation.find_all_async_aqs_filter(
        AudioPlaybackConnection.get_device_selector())
    return {d.id: d.name for d in found}


class Receiver:
    def __init__(self, log=print):
        self.log = log
        self.connections = {}  # id -> (name, connection, event token)

    async def update(self):
        """Start accepting newly paired phones and drop unpaired ones."""
        phones = await paired_phones()
        for device_id in self.connections.keys() - phones.keys():
            self.log(f"[bluetooth] {self.connections[device_id][0]} was removed")
            self._drop(device_id)
        for device_id in phones.keys() - self.connections.keys():
            await self._add(device_id, phones[device_id])

    async def _add(self, device_id, name):
        connection = AudioPlaybackConnection.try_create_from_id(device_id)
        if connection is None:
            return

        def state_changed(sender, _args):
            state = "connected" if sender.state == State.OPENED else "disconnected"
            self.log(f"[bluetooth] {name} {state}")

        token = connection.add_state_changed(state_changed)
        self.connections[device_id] = (name, connection, token)
        try:
            # start: allow the phone to connect. open: try to connect to it now.
            await connection.start_async()
            self.log(f"[bluetooth] Ready for {name}")
            result = await connection.open_async()
        except BaseException:
            self._drop(device_id)
            raise
        if result.status == OpenStatus.DENIED_BY_SYSTEM:
            self.log(f"[bluetooth] Windows refused the connection to {name}")
        elif result.status != OpenStatus.SUCCESS:
            self.log(f"[bluetooth] {name} isn't reachable yet; "
                     "choose this PC in the phone's Bluetooth menu")

    def _drop(self, device_id):
        _name, connection, token = self.connections.pop(device_id)
        connection.remove_state_changed(token)
        connection.close()

    def close(self):
        for device_id in list(self.connections):
            self._drop(device_id)


async def run_forever(step, seconds, label, log=print):
    """Repeat step; report a failure once rather than on every retry."""
    last_error = None
    while True:
        try:
            result = step()
            if asyncio.iscoroutine(result):
                await result
            last_error = None
        except Exception as error:
            if str(error) != last_error:
                log(f"[{label}] Problem, will keep retrying: {error}")
            last_error = str(error)
        await asyncio.sleep(seconds)
