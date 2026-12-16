' Run Glance with no window, appending output to its log. Waits for it to exit so
' the "Glance" scheduled task stays "running" exactly as long as Glance does.
Set WshShell = CreateObject("WScript.Shell")
Dim glanceDir : glanceDir = WshShell.ExpandEnvironmentStrings("%USERPROFILE%\.glance")
WScript.Quit WshShell.Run("cmd /c """"" & glanceDir & "\glance.exe"" --config """ & glanceDir & "\glance.yml"" >> """ & glanceDir & "\glance.log"" 2>&1""", 0, True)
