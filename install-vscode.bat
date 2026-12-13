@echo off
set "dest=%USERPROFILE%\.vscode\extensions\parsecodeproductfamily.radon-language-1.0.0"
xcopy "%~dp0vscode\*" "%dest%\" /E /I /Y
pause
