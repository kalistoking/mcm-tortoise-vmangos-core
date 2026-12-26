@echo off
cls
echo.
echo                    Welcome to the vmaps extractor and assembler
echo.
echo You need 2GB of free space in disk, CTRL+C to stop process
echo Hit Enter to start . . .
pause>nul
cls
echo.
echo.
echo.
IF EXIST Buildings\dir (ECHO The Buildings folder already exist do you want to delete it?
echo If YES hit Enter to continue if no CLOSE the program now! . . .
pause>nul
DEL /S /Q buildings)
vmapExtractor.exe
rem a crash ends with a negative code; a partial Buildings folder is not assembled
IF NOT "%ERRORLEVEL%"=="0" (echo The vmap extract tool finalized with errors.
echo Hit Enter to exit . . .
pause>nul
exit /b 1)
cls
echo.
echo.
echo.
echo Vmaps extracted check log.txt for errors, now it's time to assemble the vmaps press any key to continue . . .
pause>nul
md vmaps
vmap_assembler.exe buildings vmaps
IF NOT "%ERRORLEVEL%"=="0" (echo The vmap assembler tool finalized with errors.
echo Hit Enter to exit . . .
pause>nul
exit /b 1)
cls
echo.
echo.
echo.
echo Process done! copy vmaps folder to the MaNGOS main directory
echo Press any key to exit . . .
pause>nul
