"""Decides which audio output to use. No Windows calls, so it is easy to test."""
from dataclasses import dataclass

# Windows EndpointFormFactor values
SPEAKERS, LINE_LEVEL, HEADPHONES, HEADSET, SPDIF, DISPLAY = 1, 2, 3, 5, 8, 9

EXTERNAL_BUSES = {"USB", "BTHENUM"}
HANDS_FREE_BUS = "BTHHFENUM"  # mono, call-quality Bluetooth


@dataclass(frozen=True)
class Output:
    id: str
    name: str
    form_factor: int
    bus: str = ""


def bus_from_path(path):
    """Get the bus from a device path such as "{1}.BTHENUM\\{0000110B-...}_VID...".

    Bluetooth calls (profile 111E) are reported as HANDS_FREE_BUS.
    """
    path = path.upper().partition("}.")[2]
    if path.startswith("BTHENUM\\{0000111E-"):
        return HANDS_FREE_BUS
    return path.partition("\\")[0]


def rank(output, include_displays=False):
    """Lower is better; None means never select it automatically."""
    if output.bus.upper() == HANDS_FREE_BUS:
        return None
    if output.form_factor in (HEADPHONES, HEADSET):
        return 0
    if output.form_factor in (LINE_LEVEL, SPDIF):
        return 1
    if output.form_factor == SPEAKERS:
        return 1 if output.bus.upper() in EXTERNAL_BUSES else 3
    if output.form_factor == DISPLAY and include_displays:
        return 2
    return None


def choose(outputs, current_id=None, include_displays=False):
    """Pick the best output, keeping the current one if it ties for best."""
    ranked = [(r, o.id != current_id, o.name, o.id, o) for o in outputs
              if (r := rank(o, include_displays)) is not None]
    return min(ranked, key=lambda item: item[:4])[-1] if ranked else None


class Router:
    """Re-routes only when outputs appear or vanish, so manual choices stick."""

    def __init__(self, backend, include_displays=False, log=print):
        self.backend = backend
        self.include_displays = include_displays
        self.log = log
        self.original_id = None
        self.applied_id = None
        self._seen = None

    def update(self):
        """Check the outputs once. Returns True if the default was switched."""
        outputs = self.backend.active_outputs()
        ids = frozenset(o.id for o in outputs)
        if ids == self._seen:
            return False
        current = self.backend.default_id()
        if self._seen is None:
            self.original_id = current
        best = choose(outputs, current, self.include_displays)
        switched = best is not None and best.id != current
        if switched:
            self.backend.set_default(best.id)
            self.applied_id = best.id
        # Recorded last, so a failed switch is retried on the next update.
        self._seen = ids
        self.log(f"[audio] Playing through: {best.name}" if best
                 else "[audio] No suitable output found")
        return switched

    def restore(self):
        """Put back the original default, unless the user has since changed it."""
        if self.applied_id is None or self.original_id is None:
            return
        if self.backend.default_id() != self.applied_id:
            return
        if self.original_id != self.applied_id and self.original_id in {
                o.id for o in self.backend.active_outputs()}:
            self.backend.set_default(self.original_id)
            self.log("[audio] Restored your original output")
