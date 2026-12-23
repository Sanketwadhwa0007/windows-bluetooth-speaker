# Windows Bluetooth Speaker

Turn a Windows PC into a Bluetooth speaker for your phone. Sound goes to headphones or
external speakers when they are connected, and to the PC's own speakers when they aren't.
It can also act as a relay: phone -> PC -> Bluetooth speaker.

> **Early release.** Connecting from an Android phone has been tested. Relaying to a second
> Bluetooth device, and switching outputs during playback, have not been tested on real
> hardware yet. Reports are welcome in Issues.

## Will it work on my PC?
It uses only standard Windows features, so the PC's brand doesn't matter. You need:
- Windows 10 version 2004 or later, or Windows 11 (N editions may need the Media Feature Pack)
- A Bluetooth adapter whose driver supports receiving audio; most do. If yours doesn't,
  try the PC maker's latest Bluetooth driver or a USB Bluetooth adapter.

## Download
Get the file for your PC from [Releases](https://github.com/Sanketwadhwa0007/windows-bluetooth-speaker/releases/latest).
No Python or installation needed.

| PC | File |
|---|---|
| Most PCs (Intel or AMD) | `windows-bluetooth-speaker-x64.exe` |
| Snapdragon / ARM | `windows-bluetooth-speaker-arm64.exe` |
| Older 32-bit Windows | `windows-bluetooth-speaker-x86.exe` |

The files aren't code-signed, so Windows SmartScreen may warn about them. You can compare them
with `SHA256SUMS.txt`, or run from source instead.

## Use
In PowerShell, in the download folder (use your file's name):

1. First time: run `.\windows-bluetooth-speaker-x64.exe pair` and pair from the phone. It then keeps running as the speaker.
2. After that: double-click the file. Leave it open while you listen.
3. If the phone doesn't connect by itself, tap this PC in its Bluetooth menu. Play something.

Something wrong? Run it with `status` and include the output in your issue. It lists device
names, so remove any you'd rather not share.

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

## Run from source
Needs Python 3.10 to 3.14.

    git clone https://github.com/Sanketwadhwa0007/windows-bluetooth-speaker.git
    cd windows-bluetooth-speaker
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .\speaker.bat pair

## Tests
    .venv\Scripts\python -m pip install pytest
    .venv\Scripts\python -m pytest
