# Radon 1.0 — initial implementation
Requires Python 3.10+ (with Tk for desktop apps). No pip dependencies.
Open this folder in VS Code. Run install-vscode.bat and restart VS Code.
PowerShell: `py radon.py run examples/hello.rad` or `.\radon.bat run examples/hello.rad`.
Commands: run, check, build (exports a standalone Python source file, not an exe).
Run examples/app.rad for desktop UI; examples/web.rad generates index.html.
Radon translates a small set of syntax additions into Python and supports Python expressions, classes, imports, loops, exceptions and standard library. `let` and `const` are declaration aliases; const is not enforced. Use # comments or standalone // comments. Indent with four spaces. Use true, false, null or Python equivalents. Prefer single-line statements and strings for Radon-specific syntax; multiline strings are not fully supported by the translator. Python modules can be imported directly. Radon files are trusted executable code, not sandboxed.
App methods: label(text,size), input(value), button(text,callback), checkbox(text), alert(message), after(ms,callback), show(). Widgets are Tk widgets; use get() and configure().
Page methods: heading(text), text(text), button(text, JavaScript action), input(placeholder, attributes), element(tag,text,attributes), style(CSS), script(JavaScript), save(path), open(path). Websites export static HTML; browser logic uses JavaScript, not Radon. No web server included; use `py -m http.server 8000` to serve generated files locally.
