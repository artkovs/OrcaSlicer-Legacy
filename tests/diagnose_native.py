"""Generate G-code evidence for both engines, without stopping on the first mismatch."""
import math
import sys
from collections import Counter
from pathlib import Path

from test_native_legacy import slice_coupon


def inspect(path):
    x = y = 0.
    layer = 0
    role = ''
    totals = Counter()
    for line in path.read_text().splitlines():
        if line.startswith(';LAYER_CHANGE'):
            layer += 1
        if line.startswith(';TYPE:'):
            role = line[6:]
        fields = line.partition(';')[0].split()
        if not fields or fields[0] not in ('G0', 'G1'):
            continue
        coords = {arg[0]: float(arg[1:]) for arg in fields[1:] if arg[0] in 'EXY'}
        xx, yy = coords.get('X', x), coords.get('Y', y)
        if layer > 1 and coords.get('E', 0.) > 0 and (x, y) != (xx, yy):
            totals[role] += math.hypot(xx-x, yy-y)
        x, y = xx, yy
    return {key: round(value, 3) for key, value in totals.items()}


def main():
    current, reference = (Path(value).resolve() for value in sys.argv[1:])
    model = Path(__file__).with_name('shell_coupon.stl').resolve()
    work = Path('diagnostics').resolve()
    work.mkdir(exist_ok=True)
    for mode in ('off', 'displacement', 'extrusion', 'combined'):
        for name, binary, algorithm in (('2.4.2', reference, None), ('native', current, 'legacy_242')):
            directory = work / f'{mode}-{name}'
            try:
                values, _ = slice_coupon(binary, model, directory, mode, algorithm)
            except RuntimeError as err:
                summary = " ".join(str(err).split())[:500]
                print(f"::notice::{mode} {name} slicing error: {summary}", flush=True)
                continue
            path = directory / "plate_1.gcode"
            print(f'::notice::{mode} {name} {inspect(path)} '
                  f'volume={values["model_volume_mm3"]:.2f} outer_width={values["min"]:.4f}..{values["max"]:.4f}', flush=True)


if __name__ == '__main__':
    main()
