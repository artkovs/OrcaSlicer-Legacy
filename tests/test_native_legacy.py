"""Compare the bundled native legacy path with the official OrcaSlicer 2.4.2 CLI."""
import argparse
import json
from collections import defaultdict
from statistics import mean
import subprocess
import tempfile
from pathlib import Path

from metrics import metrics


def slice_coupon(binary, model, directory, mode, algorithm):
    directory.mkdir()
    cmd = [
        binary, '--slice', '1', '--arrange', '1', '--wall-generator', 'arachne',
        '--nozzle-diameter', '.4', '--layer-height', '.2',
        '--initial-layer-print-height', '.2', '--line-width', '.6',
        '--outer-wall-line-width', '.6', '--inner-wall-line-width', '.6',
        '--layer-change-gcode', 'G92 E0', '--outputdir', directory,
        '--fuzzy-skin', 'none' if mode == 'off' else 'external',
        '--fuzzy-skin-mode', 'displacement' if mode == 'off' else mode,
        '--fuzzy-skin-point-distance', '.3', '--fuzzy-skin-thickness', '.2',
        '--fuzzy-skin-noise-type', 'voronoi', '--fuzzy-skin-scale', '2',
    ]
    if algorithm:
        cmd.extend(['--fuzzy-skin-arachne-algorithm', algorithm])
    proc = subprocess.run([*cmd, model], cwd=directory, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        raise RuntimeError(proc.stdout)
    gcode = directory / 'plate_1.gcode'
    return metrics(gcode), envelopes(gcode)


def envelopes(gcode):
    layers = defaultdict(list)
    layer, outer = 0, False
    x, y = 0., 0.
    for line in gcode.read_text().splitlines():
        if line.startswith(';LAYER_CHANGE'):
            layer += 1
        elif line.startswith(';TYPE:'):
            outer = line[6:] == 'Outer wall'
        fields = line.partition(';')[0].split()
        if not fields or fields[0] not in ('G0', 'G1'):
            continue
        coords = {arg[0]: float(arg[1:]) for arg in fields[1:] if arg[0] in 'EXY'}
        xx, yy = coords.get('X', x), coords.get('Y', y)
        if layer > 1 and outer and coords.get('E', 0.) > 0 and (x, y) != (xx, yy):
            layers[layer].extend(((x, y), (xx, yy)))
        x, y = xx, yy
    return {layer: (min(x), max(x), min(y), max(y))
            for layer, points in layers.items() for x, y in (list(zip(*points)),)}


def xy_texture_envelope(smooth, textured):
    layers = smooth.keys() & textured.keys()
    if not layers:
        raise RuntimeError('No matching outer wall layers for XY comparison')
    return mean(abs(a - b) for layer in layers
                for a, b in zip(smooth[layer], textured[layer]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('reference', type=Path)
    parser.add_argument('--reference-self-check', action='store_true')
    args = parser.parse_args()
    model = Path(__file__).with_name('shell_coupon.stl').resolve()
    with tempfile.TemporaryDirectory() as work:
        for mode in ('off', 'displacement', 'extrusion', 'combined'):
            workdir = Path(work)
            stock, stock_xy = slice_coupon(args.reference.resolve(), model, workdir / f'old-{mode}', mode, None)
            current, current_xy = slice_coupon(args.binary.resolve(), model, workdir / f'new-{mode}', mode,
                                   None if args.reference_self_check else 'legacy_242')
            if mode == 'off':
                stock_smooth, current_smooth = stock_xy, current_xy
            stock_shift = xy_texture_envelope(stock_smooth, stock_xy)
            current_shift = xy_texture_envelope(current_smooth, current_xy)
            print(f'{mode}: XY envelope change {stock_shift:.4f} mm (2.4.2), {current_shift:.4f} mm (native legacy)', flush=True)
            if abs(stock_shift - current_shift) > .05:
                raise RuntimeError(f'{mode}: XY envelope changes differ by more than 0.05 mm')
            keys = ('length_mm', 'volume_mm3', 'mean', 'below_pct', 'min', 'max')
            print(json.dumps({'mode': mode, 'reference': {k: stock[k] for k in keys},
                              'native_legacy': {k: current[k] for k in keys}}), flush=True)
            # Sample placement is random even with the same Voronoi field.
            # Compare length and material rather than matching individual samples.
            for k, relative in [('length_mm', .07), ('volume_mm3', .10), ('mean', .07)]:
                if abs(stock[k] - current[k]) > stock[k] * relative:
                    raise RuntimeError(f'{mode}: {k} differs by more than {relative:.0%}')


if __name__ == '__main__':
    main()
