# OrcaSlicer 2.5.3 with native Legacy Arachne and Fuzzy Skin

The application starts from upstream OrcaSlicer 2.5.3
(`40c05129f566f3aef354ef4f9a6b3761fc678365`). Under Fuzzy Skin,
**Legacy Arachne + Legacy Fuzzy Skin (2.4.2)** switches the Arachne wall-generation
path to code from upstream 2.4.2 (`8500fcdccaa10b5099ac20d252af3a7c560046f1`).
It includes the old perimeter ordering, overhang path conversion and texture
calculations. Classic and the default Modern modes retain the previous paths.
The compatibility mode shipped in the first release is still selectable.

The older Arachne core and Clipper path clipping are compiled separately.
The 2.5.3 application continues to supply the layer geometry and consume the
resulting perimeters and infill contours. Modern fill implementations still
run against those contours. This mode uses historical width handling. The
additional experimental width-limit option is available in the other modes.

## Reproduce the Apple Silicon build

Use the macOS ARM64 build workflow in this repository. It checks out the
specified upstream commit and installs the tools through Homebrew. To apply
the patches manually from that checkout:

```bash
git apply /path/to/legacy-fuzzy-skin.patch
gzip -dc /path/to/legacy-arachne-242.patch.gz | git apply
git apply /path/to/legacy-voronoi-abi.patch
./build_release_macos.sh -dx -a arm64 -j 3
./build_release_macos.sh -sx -a arm64 -j 3
```

The workflow compares both versions on a generated fluted shell with texture
disabled and in all three modes. It checks the outer wall XY envelope, total
path length, length-weighted width and commanded material volume. Random sample
placement requires tolerance. The workflow also runs the prior 24 compatibility
cases and verifies the disk image. It uses no private project files.

The included Cura-derived code retains its source notices and AGPL terms.
