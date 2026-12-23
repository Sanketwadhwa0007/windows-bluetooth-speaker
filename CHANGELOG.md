# Changelog

## 0.2.0 - 2026-12-24
- Standalone .exe files for x64, x86 and ARM64; Python is no longer needed
- Bluetooth and USB outputs are recognised whichever vendor's audio driver is used
- Virtual audio devices are never chosen automatically
- Clear messages for old Windows versions, missing Bluetooth and missing media features
- `status` shows details useful for troubleshooting

## 0.1.0 - 2026-12-24
First release.
- Receive Bluetooth audio from paired phones
- Automatic output priority: headphones, external speakers, PC speakers
- Relay to Bluetooth speakers and headphones, avoiding call-quality "Hands-Free" outputs
- `run`, `pair` and `status` commands, and `--include-displays` for HDMI/DisplayPort audio
