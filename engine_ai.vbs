' engine_ai.vbs
' Double-click this file on Windows to launch the AI Diagnostic Agent System.
' Place this file in the same folder as main.py and finalEngineData.csv.

Dim objShell
Set objShell = CreateObject("WScript.Shell")

' Get the folder where this .vbs file lives
Dim scriptDir
scriptDir = Left(WScript.ScriptFullName, InStrRev(WScript.ScriptFullName, "\"))

' Run main.py using Python, keeping the window open (cmd /k)
objShell.Run "cmd /k cd /d """ & scriptDir & """ && python main.py", 1, False

Set objShell = Nothing