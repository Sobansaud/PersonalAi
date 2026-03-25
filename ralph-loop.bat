@echo off
setlocal

:: Ralph Wiggum Loop Runner
:: Implements the Claude reasoning loop for Silver Tier using the Ralph Wiggum pattern

set MAX_ITERATIONS=10

:: Parse command line arguments
:parse_args
if "%~1"=="" goto :run_loop
if "%~1"=="--max-iterations" (
    set MAX_ITERATIONS=%2
    shift
    shift
    goto :parse_args
)
shift
goto :parse_args

:run_loop
echo Running Ralph Wiggum Loop...
echo Max iterations: %MAX_ITERATIONS%

python tools/ralph_loop_runner.py --max-iterations %MAX_ITERATIONS%

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Ralph Wiggum Loop completed successfully!
    echo TASK_COMPLETE
) else (
    echo.
    echo Ralph Wiggum Loop encountered an error.
)

endlocal