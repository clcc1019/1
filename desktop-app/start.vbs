Set ws = CreateObject("Wscript.Shell")
ws.CurrentDirectory = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
ws.Run "node server.js", 0, False
WScript.Sleep 2000
ws.Run "http://localhost:5000"
