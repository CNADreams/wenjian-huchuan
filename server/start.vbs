' phone-share : start the file server without a visible window
' double-click this file, or let it run from the Startup folder
Set fso = CreateObject("Scripting.FileSystemObject")
base = fso.GetParentFolderName(WScript.ScriptFullName)
py = base & "\python\pythonw.exe"
If Not fso.FileExists(py) Then py = base & "\python\python.exe"
If Not fso.FileExists(py) Then
  MsgBox "python not found in: " & base & "\python", 16, "phone-share"
  WScript.Quit 1
End If
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = base
sh.Run """" & py & """ """ & base & "\serve.py"" 8080", 0, False
