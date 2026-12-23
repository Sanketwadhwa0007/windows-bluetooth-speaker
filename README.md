# Windows Bluetooth Speaker

Turn a Windows PC into a Bluetooth speaker for your phone. Sound goes to headphones or
external speakers when they are connected, and to the PC's own speakers when they aren't.
It can also act as a relay: phone -> PC -> Bluetooth speaker.

> **Early release.** Connecting from an Android phone has been tested. Relaying to a second
> Bluetooth device, and switching outputs during playback, have not been tested on real
> hardware yet. Reports are welcome in Issues.

## Requirements
- Windows 10 version 2004 or later, or Windows 11
- A Bluetooth adapter
- Python 3.11 (the version it has been tested with)

## Setup
In PowerShell:

    git clone https://github.com/Sanketwadhwa0007/windows-bluetooth-speaker.git
    cd windows-bluetooth-speaker
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

## Use
1. First time: run `.\speaker.bat pair` and pair from the phone. It then keeps running as the speaker.
2. After that: run `.\speaker.bat` (or double-click it). Leave it open while you listen.
3. If the phone doesn't connect by itself, tap this PC in its Bluetooth menu. Play something.

`.\speaker.bat status` lists the outputs and paired phones.

## Where sound goes
1. Headphones or headset (jack, USB, Bluetooth)
2. External speakers (USB, Bluetooth, line-out, optical)
3. HDMI/DisplayPort screens, only with `--include-displays`
4. The PC's own speakers

This changes the Windows default output, so other apps follow it too. A manual choice in
Windows is kept until an output is plugged in or removed. Ctrl+C restores the original output;
closing the window does not.

## Relay to a Bluetooth speaker or headphones
Pair the speaker with this PC in Windows Bluetooth settings and connect it. Sound from the
phone then goes phone -> PC -> speaker. If it disconnects, sound returns to the next output
in the list. Expect extra delay and, as both links share one radio, possible dropouts.

## Limits
- Music and media only; phone calls are not played through the PC.
- One output at a time.
- Bluetooth adds delay, so video may be out of sync, especially when relaying.

## How it works
Windows' `AudioPlaybackConnection` API receives the phone's audio. The app checks the connected
outputs every second and sets the Windows default output using
[pycaw](https://github.com/AndreMiras/pycaw).

## Tests
    .venv\Scripts\python -m pip install pytest
    .venv\Scripts\python -m pytest
