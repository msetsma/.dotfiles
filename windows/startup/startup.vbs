Set WshShell = CreateObject("WScript.Shell")

' Start komorebi with whkd
WshShell.Run "komorebic start --whkd", 0, True
