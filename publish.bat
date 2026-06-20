@echo off
REM One-click publish: rebuild manifest from icons, stage, commit, push.
cd /d "%~dp0"

echo Regenerating manifest...
python gen_manifest.py
if errorlevel 1 (
  echo.
  echo Manifest generation failed - aborting.
  pause
  exit /b 1
)

git add -A

git diff --cached --quiet
if not errorlevel 1 (
  echo.
  echo No changes to publish.
  pause
  exit /b 0
)

set "msg="
set /p "msg=Commit message: "
if "%msg%"=="" set "msg=Update quiz"

git commit -m "%msg%"
if errorlevel 1 ( echo Commit failed. & pause & exit /b 1 )

git push
if errorlevel 1 ( echo Push failed - check connection/credentials. & pause & exit /b 1 )

echo.
echo Published! Live at https://ashgasparyancs.github.io/tf2-weapon-quiz/
pause
