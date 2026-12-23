import argparse
import asyncio
import os
import platform

from .windows_audio import WindowsAudio  # first: sets the COM threading mode
from .receiver import Receiver, paired_phones, run_forever
from .routing import Router, choose


def log(message):
    print(message, flush=True)


async def run(args):
    router = Router(WindowsAudio(), args.include_displays, log)
    receiver = Receiver(log)
    log(f'This PC is now a Bluetooth speaker: "{platform.node()}". Ctrl+C to stop.')
    if not await paired_phones():
        log("No paired phone yet. Run with 'pair' to open Bluetooth settings.")
    try:
        await asyncio.gather(
            run_forever(router.update, 1, "audio", log),
            run_forever(receiver.update, 3, "bluetooth", log))
    finally:
        receiver.close()
        router.restore()


async def status(args):
    audio = WindowsAudio()
    outputs, current = audio.active_outputs(), audio.default_id()
    best = choose(outputs, current, args.include_displays)
    log("Audio outputs:")
    for output in outputs:
        notes = [n for n, on in (("current", output.id == current),
                                 ("would be used", output == best)) if on]
        log(f"  {output.name}" + (f"  <- {', '.join(notes)}" if notes else ""))
    phones = await paired_phones()
    log("Paired phones: " + (", ".join(phones.values()) or "none"))


def main():
    parser = argparse.ArgumentParser(
        prog="btspeaker", description="Use this PC as a Bluetooth speaker.")
    parser.add_argument("command", nargs="?", default="run",
                        choices=("run", "status", "pair"))
    parser.add_argument("--include-displays", action="store_true",
                        help="prefer HDMI/DisplayPort audio over the PC's own speakers")
    args = parser.parse_args()
    if args.command == "pair":
        os.startfile("ms-settings:bluetooth")
        log(f'Keep the settings window open and pick "{platform.node()}" on your phone. '
            "It will connect here once paired.")
    try:
        asyncio.run(status(args) if args.command == "status" else run(args))
    except KeyboardInterrupt:
        log("Stopped.")


if __name__ == "__main__":
    main()
