# Radon 1.0.0 advanced update
Merge into your Radon folder. Run install-vscode.bat, restart VS Code. Python 3.10+ required. Ctrl+F5 runs the active Radon file. Syntax diagnostics run on save; completions are keyword/API suggestions, not type-aware. Configure radon.python and radon.runtime in VS Code if needed. Only run trusted projects.

CLI: run, check, build (Python export), diagnostics (JSON), new (project folder), install (pip package, installed into the active Python environment). Example: py radon.py new myproject. py radon.py install requests. No native compiler or independent package registry.

New APIs: Files.exists/list/mkdir/copy/move/remove/read_bytes/write_bytes/glob; Events.on/off/emit; Timer.elapsed/reset; clamp, lerp, sleep, uid, encode64/decode64, compress/decompress, env, run_process (argument list), password_hash/password_verify. See examples/advanced.rad. All previous standard library APIs and tween engine retained. Python imports allow access to additional libraries. Constants are not enforced; translator is still line-based. Server is development-only. GUI and VS Code integration require Windows testing.
