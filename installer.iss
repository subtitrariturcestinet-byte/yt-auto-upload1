; installer.iss
; ---------------------------------------------------------
; Inno Setup script — YTAutoUploader.exe ko ek asal Windows
; installer (Setup.exe) mein badalta hai:
;   - Install wizard (Next > Next > Install jaisa har normal software)
;   - Start Menu shortcut
;   - (optional) Desktop shortcut checkbox
;   - Control Panel > "Add or Remove Programs" mein listing
;   - Proper Uninstaller
;
; Isse compile karne ke liye Inno Setup chahiye (free):
;   https://jrsoftware.org/isdl.php
; Phir ya to Inno Setup Compiler mein ye file kholo aur "Compile"
; dabao, ya build_installer.bat chalao (wo khud ye kaam karta hai).
; ---------------------------------------------------------

#define MyAppName "YouTube Auto Upload Agent"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Your Name"
#define MyAppExeName "YTAutoUploader.exe"

[Setup]
AppId={{B7B6C6A1-7E2D-4B7F-9C3A-YTAUTOUPLOADER}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=installer_output
OutputBaseFilename=YTAutoUploader_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; The single-file exe built by build_exe.bat (via PyInstaller)
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; Ship a fresh channels_config.py template + README next to the exe so
; the user can edit their channel names/tags without needing Python.
Source: "channels_config.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent
