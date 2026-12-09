import json
import sys
from pathlib import Path

profiles, output = map(Path, sys.argv[1:])
for size in ("0.2", "0.4", "0.6", "0.8"):
    settings = {}
    name = f"Bambu Lab X2D {size} nozzle"
    while name:
        current = json.loads((profiles / (name + ".json")).read_text())
        settings = {**current, **settings}
        name = current.get("inherits")
    directory = output / f"X2D-{size}"
    directory.mkdir(exist_ok=True, parents=True)
    for key in ("machine_start_gcode", "machine_end_gcode", "change_filament_gcode", "layer_change_gcode", "time_lapse_gcode"):
        assert isinstance(settings[key], str) and settings[key]
        (directory / (key + ".txt")).write_text(settings[key])
