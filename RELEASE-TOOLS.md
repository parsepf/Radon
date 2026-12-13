Radon 1.0.0 release tooling (Windows)

Merge into the existing Radon folder. Preserve your custom icon by backing up vscode/icons first.
Run install-vscode.bat and setup-debugger.bat, restart VS Code. Open a .rad file, select Run and Debug, choose Radon. Set a breakpoint on an executable line and use F5. The adapter uses debugpy and the Python-backed runtime; breakpoint behavior needs live VS Code verification. Set radon.python to the full python.exe path if needed.

Run py gui-test.py to verify GUI controls and tween timing on Windows.
Run powershell -ExecutionPolicy Bypass -File build-release.ps1 to build Radon-Windows.zip locally. Extract that ZIP on a target Windows computer and run Install Radon.bat. The frozen runtime includes Python; the extension's current source-based debugging and diagnostics still require separately installed Python. Frozen runtime package installation and Python export are not supported reliably; use the source runtime for development.

Run powershell -ExecutionPolicy Bypass -File compile-native.ps1 -File examples/hello.rad to compile a simple program via Nuitka. Requires a Windows C compiler (Nuitka can download one), internet and Python. Dynamic imports of .rad modules and external assets may need additional packaging; not all scripts compile automatically. Output is in native-build. This is Python-to-C compilation, not an independent Radon machine-code compiler.

Verified here: Linux GUI smoke test using Xvfb, advanced runtime tests, JavaScript syntax. Windows builds and live VS Code debugging remain unverified.
