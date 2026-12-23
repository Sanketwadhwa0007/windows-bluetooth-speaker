import argparse
import asyncio
import os
import platform
import sys

from . import __version__, system
from .windows_audio import COMError, WindowsAudio  # before receiver: sets the COM threading mode
from .receiver import Receiver, paired_phones, run_forever
from .routing import Router, choose


def log(message):
    print(message, flush=True)


async def run(args):
    router = Router(WindowsAudio(), args.include_displays, log)
    receiver = Receiver(log)
    try:
        phones = await paired_phones()
    except OSError as error:
        log(f"This Windows installation can't receive Bluetooth audio: {error}")
        log("On Windows N editions, install the Media Feature Pack and restart.")
        return 1
    log(f'This PC is now a Bluetooth speaker: "{platform.node()}". Ctrl+C to stop.')
    if not system.bluetooth_on():
        log("Bluetooth is off, or this PC has no Bluetooth adapter. Waiting for it.")
    elif not phones:
        log("No paired phone yet. Run with 'pair' to open Bluetooth settings.")
    try:
        await asyncio.gather(
            run_forever(router.update, 1, "audio", log),
            run_forever(receiver.update, 3, "bluetooth", log))
    finally:
        receiver.close()
        router.restore()


async def status(args):
    """Report on every part, even if one of them is missing or broken."""
    log(f"Version {__version__}, {system.describe()}")
    log("Bluetooth: " + ("on" if system.bluetooth_on() else "off or no adapter"))
    try:
        phones = await paired_phones()
        log("Paired phones: " + (", ".join(phones.values()) or "none"))
    except OSError as error:
        log(f"Paired phones: not available ({error})")
    try:
        audio = WindowsAudio()
        outputs, current = audio.active_outputs(), audio.default_id()
    except (OSError, COMError) as error:
        log(f"Audio outputs: not available ({error})")
        return
    best = choose(outputs, current, args.include_displays)
    log("Audio outputs:" + ("" if outputs else " none"))
    for output in outputs:
        notes = [n for n, on in (("current", output.id == current),
                                 ("would be used", output == best)) if on]
        log(f"  {output.name} [{output.bus or 'unknown'}, type {output.form_factor}]"
            + (f"  <- {', '.join(notes)}" if notes else ""))


def main():
    # Device names can hold characters that an older console can't show.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(
        prog="btspeaker", description="Use this PC as a Bluetooth speaker.")
    parser.add_argument("command", nargs="?", default="run",
                        choices=("run", "status", "pair"))
    parser.add_argument("--include-displays", action="store_true",
                        help="prefer HDMI/DisplayPort audio over the PC's own speakers")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args()
    problem = system.windows_problem()
    if problem:
        log(problem)
        return 1
    if args.command == "pair":
        os.startfile("ms-settings:bluetooth")
        log(f'Keep the settings window open and pick "{platform.node()}" on your phone. '
            "It will connect here once paired.")
    try:
        return asyncio.run(status(args) if args.command == "status" else run(args))
    except KeyboardInterrupt:
        log("Stopped.")


if __name__ == "__main__":
    sys.exit(main())
