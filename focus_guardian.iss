; Установщик Focus Guardian Pro. Ставится в профиль пользователя:
; приложению нужна запись в config\ и логи рядом с exe, а в Program Files её нет.
#define AppName "Focus Guardian Pro"
#define AppVersion "2.0.0"
#define AppExe "FocusGuardianPro.exe"

[Setup]
SetupIconFile=logo.ico
AppId={{6F1B2C84-5D3A-4E7B-9A10-F0C5D2A7E931}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\FocusGuardianPro
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
OutputDir=installer_out
OutputBaseFilename=FocusGuardianPro-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\{#AppExe}

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Ярлык на рабочем столе"; Flags: unchecked

[Files]
Source: "logo.ico"; DestDir: "{app}"
Source: "dist\FocusGuardianPro\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
; WorkingDir важен: конфиги и логи создаются относительно рабочей папки
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; IconFilename: "{app}\logo.ico"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; IconFilename: "{app}\logo.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Description: "Запустить {#AppName}"; Flags: nowait postinstall skipifsilent
