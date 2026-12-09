# OrcaSlicer Dual for Apple Silicon

Open the DMG and drag OrcaSlicer Dual to Applications. Use the usual Slice plate button for OrcaSlicer 2.5.3. File → Slice plate with Legacy 2.4.2 exports the selected plate in a separate process using the official 2.4.2 engine, with a temporary snapshot of the current in-memory project. The installed app contains both engines. In Russian the command is «Файл → Нарезать стол движком Legacy 2.4.2».

Legacy exports a separate .gcode file. Open it in G-code Viewer to inspect it. The main plate preview and printer send controls refer to the normal 2.5.3 slice. Only settings supported by 2.4.2 take effect in the Legacy slice. Object and plate settings are included in the 3MF snapshot. An X2D dialog offers the stock 2.4.2 machine start/end, tool-change, layer-change and timelapse macros for that nozzle size. Choosing No retains the project macros, which may contain unsupported variables. Review any customizations before choosing the stock macros. No scripts or profiles in the original project are overwritten.

## Build and verification

On Apple Silicon follow .github/workflows/build-m3.yml. Check out upstream 2.5.3 commit 40c05129f566f3aef354ef4f9a6b3761fc678365, apply dual/menu.patch, and build using build_release_macos.sh. Place the resulting OrcaSlicer.app in the root of this repository, set RUNNER_TEMP to a temporary directory, then run bash dual/package.sh. The script verifies the upstream 2.4.2 image digest, checks both executable architectures, tests exported 2.5.3 projects in all three texture modes and with texture off, signs the application ad hoc and verifies the DMG. The app is not Apple notarized. Physical printing is a separate test.

Upstream source and AGPL license: https://github.com/OrcaSlicer/OrcaSlicer/tree/v2.4.2 and https://github.com/OrcaSlicer/OrcaSlicer/tree/v2.5.3. The earlier experimental patch files in the history are not applied by this build.
