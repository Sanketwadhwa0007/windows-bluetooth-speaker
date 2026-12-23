import pytest

from btspeaker.routing import Output, Router, bus_from_path, choose

SPEAKERS = Output("spk", "Speakers", 1, "INTELAUDIO")
JACK = Output("jack", "Headphones", 3, "INTELAUDIO")
MONITOR = Output("hdmi", "Monitor", 9, "HDAUDIO")
USB = Output("usb", "USB speakers", 1, "USB")
HANDS_FREE = Output("hf", "Headset Hands-Free", 5, "BTHHFENUM")


class FakeAudio:
    def __init__(self, outputs, default):
        self.outputs, self.default, self.fail = outputs, default, False

    def active_outputs(self):
        return self.outputs

    def default_id(self):
        return self.default

    def set_default(self, device_id):
        if self.fail:
            raise OSError("busy")
        self.default = device_id


def router(audio):
    return Router(audio, log=lambda _: None)


@pytest.mark.parametrize("outputs,expected", [
    ([SPEAKERS, JACK, MONITOR], JACK),
    ([SPEAKERS, MONITOR], SPEAKERS),
    ([SPEAKERS, USB], USB),
    ([USB, JACK], JACK),
    ([SPEAKERS, HANDS_FREE], SPEAKERS),
    ([], None),
])
def test_priority(outputs, expected):
    assert choose(outputs) == expected


def test_displays_are_opt_in():
    assert choose([SPEAKERS, MONITOR], include_displays=True) == MONITOR


def test_tie_keeps_current_output():
    other = Output("a", "A headphones", 3, "BTHENUM")
    assert choose([other, JACK], current_id="jack") == JACK


def test_plug_and_unplug():
    audio = FakeAudio([SPEAKERS], "spk")
    r = router(audio)
    r.update()
    audio.outputs = [SPEAKERS, JACK]
    assert r.update() and audio.default == "jack"
    audio.outputs = [SPEAKERS]
    assert r.update() and audio.default == "spk"


def test_manual_choice_sticks_and_is_not_undone_on_exit():
    audio = FakeAudio([SPEAKERS, JACK], "spk")
    r = router(audio)
    r.update()
    audio.default = "spk"
    assert not r.update()
    r.restore()
    assert audio.default == "spk"


def test_restore_original_on_exit():
    audio = FakeAudio([SPEAKERS, MONITOR], "hdmi")
    r = router(audio)
    r.update()
    assert audio.default == "spk"
    r.restore()
    assert audio.default == "hdmi"


def test_failed_switch_is_retried():
    audio = FakeAudio([SPEAKERS, JACK], "spk")
    r = router(audio)
    audio.fail = True
    with pytest.raises(OSError):
        r.update()
    audio.fail = False
    assert r.update() and audio.default == "jack"


@pytest.mark.parametrize("path,bus", [
    (r"{1}.BTHENUM\{0000110B-0000-1000-8000-00805F9B34FB}_VID&000103E0", "BTHENUM"),
    (r"{1}.BTHENUM\{0000111E-0000-1000-8000-00805F9B34FB}_HCIBYPASS", "BTHHFENUM"),
    (r"{1}.INTELAUDIO\FUNC_01&VEN_10EC", "INTELAUDIO"),
    ("", ""),
])
def test_bus_from_path(path, bus):
    assert bus_from_path(path) == bus


def test_bluetooth_speaker_beats_current_laptop_speakers():
    soundbar = Output("bt", "Soundbar", 1, "BTHENUM")
    assert choose([SPEAKERS, soundbar], current_id="spk") == soundbar
