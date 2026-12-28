[Setup]
AppName=مغامرة الشامي
AppVersion=1.1.1
AppPublisher=Omar Yakan
DefaultDirName={autopf}\MughamaraAlShami
DefaultGroupName=مغامرة الشامي
OutputDir=..\dist
OutputBaseFilename=MughamaraAlShami-Setup-v1.1.1
SetupIconFile=icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
DisableProgramGroupPage=yes

[Languages]
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "إنشاء اختصار على سطح المكتب"; GroupDescription: "اختصارات إضافية:"

[Files]
Source: "..\dist\MughamaraAlShami\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\مغامرة الشامي"; Filename: "{app}\MughamaraAlShami.exe"
Name: "{autodesktop}\مغامرة الشامي"; Filename: "{app}\MughamaraAlShami.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\MughamaraAlShami.exe"; Description: "تشغيل مغامرة الشامي"; Flags: nowait postinstall skipifsilent
