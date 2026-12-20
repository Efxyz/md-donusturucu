# Creates or updates the Desktop shortcut for MD Donusturucu.
# Uses [char] code points to avoid Windows PowerShell 5.1 UTF-8/ANSI encoding issues.

$ErrorActionPreference = 'Stop'

$projectRoot = $PSScriptRoot
$pythonwPath = Join-Path $projectRoot '.venv\Scripts\pythonw.exe'
$appPath = Join-Path $projectRoot 'app.py'
$iconPath = Join-Path $projectRoot 'assets\app_icon.ico'

if (-not (Test-Path $pythonwPath)) {
    throw "pythonw.exe not found: $pythonwPath"
}
if (-not (Test-Path $appPath)) {
    throw "app.py not found: $appPath"
}
if (-not (Test-Path $iconPath)) {
    throw "app_icon.ico not found: $iconPath"
}

$desktopDir = [Environment]::GetFolderPath('Desktop')
$shortcutName = "MD D" + [char]0x00F6 + "n" + [char]0x00FC + [char]0x015F + "t" + [char]0x00FC + "r" + [char]0x00FC + "c" + [char]0x00FC + ".lnk"
$shortcutPath = Join-Path $desktopDir $shortcutName

$description = "Microsoft MarkItDown ile dosyalar" + [char]0x0131 + " Markdown (.md) format" + [char]0x0131 + "na d" + [char]0x00F6 + "n" + [char]0x00FC + [char]0x015F + "t" + [char]0x00FC + "r" + [char]0x00FC + "r"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $pythonwPath
$shortcut.Arguments = "`"$appPath`""
$shortcut.WorkingDirectory = $projectRoot
$shortcut.IconLocation = "$iconPath,0"
$shortcut.Description = $description
$shortcut.Save()

Write-Output "Shortcut created: $shortcutPath"
