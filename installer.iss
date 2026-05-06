; ============================================================================
; ProTranslator - Inno Setup Installer Script
; ============================================================================
; Hướng dẫn:
; 1. Build app trước bằng PyInstaller (chế độ one-folder):
;    pyinstaller protranslator.spec --clean --noconfirm
; 2. Mở file này bằng Inno Setup Compiler
; 3. Bấm F9 hoặc Build → Compile
; 4. Output: Output\ProTranslator-Setup-1.0.0.exe
; ============================================================================

#define AppName "ProTranslator"
#define AppVersion "1.0.0"
#define AppPublisher "ProTranslator"
#define AppURL "https://github.com/yourname/protranslator"
#define AppExeName "ProTranslator.exe"

[Setup]
; AppId = GUID duy nhất, KHÔNG ĐỔI giữa các phiên bản (để upgrade nhận diện được)
AppId={{B8E5F3A1-7C2D-4F9E-A1B3-5D8C9E2F4A6B}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
AppUpdatesURL={#AppURL}

; Đường dẫn cài đặt mặc định
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
AllowNoIcons=yes

; Output
OutputDir=Output
OutputBaseFilename=ProTranslator-Setup-{#AppVersion}
; SetupIconFile=assets\icon.ico        ; Bỏ comment khi có icon
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern

; Yêu cầu hệ thống
MinVersion=10.0                         ; Windows 10 trở lên
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; Privileges
PrivilegesRequired=lowest                ; Cài cho user hiện tại, không cần admin
PrivilegesRequiredOverridesAllowed=dialog

; Uninstall
UninstallDisplayName={#AppName}
; UninstallDisplayIcon={app}\{#AppExeName}

[Languages]
Name: "vietnamese"; MessagesFile: "compiler:Languages\Vietnamese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Tạo shortcut trên Desktop"; GroupDescription: "Shortcut bổ sung:"; Flags: unchecked
Name: "quicklaunchicon"; Description: "Tạo shortcut Quick Launch"; GroupDescription: "Shortcut bổ sung:"; Flags: unchecked

[Files]
; Copy toàn bộ output từ PyInstaller one-folder mode
Source: "dist\ProTranslator\ProTranslator.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\ProTranslator\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; README + License
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Start Menu
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExeName}"
Name: "{autoprograms}\Gỡ cài đặt {#AppName}"; Filename: "{uninstallexe}"

; Desktop (tùy chọn)
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

; Quick Launch (tùy chọn)
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: quicklaunchicon

[Run]
; Cho phép chạy app ngay sau khi cài xong
Filename: "{app}\{#AppExeName}"; Description: "Khởi động {#AppName} ngay"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Khi gỡ cài đặt, KHÔNG xóa config của user (để giữ API key cho lần cài lại)
; Nếu muốn xóa cả config thì bỏ comment dòng dưới:
; Type: filesandordirs; Name: "{userappdata}\ProTranslator"

[Code]
// Kiểm tra phiên bản đã cài trước, nếu có thì gỡ trước
function GetUninstallString(): String;
var
  sUnInstPath: String;
  sUnInstallString: String;
begin
  sUnInstPath := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{#emit SetupSetting("AppId")}_is1';
  sUnInstallString := '';
  if not RegQueryStringValue(HKLM, sUnInstPath, 'UninstallString', sUnInstallString) then
    RegQueryStringValue(HKCU, sUnInstPath, 'UninstallString', sUnInstallString);
  Result := sUnInstallString;
end;

function IsUpgrade(): Boolean;
begin
  Result := (GetUninstallString() <> '');
end;

function InitializeSetup(): Boolean;
var
  V: Integer;
  iResultCode: Integer;
  sUnInstallString: String;
begin
  Result := True;
  if RegValueExists(HKEY_LOCAL_MACHINE, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{#emit SetupSetting("AppId")}_is1', 'UninstallString') then
  begin
    V := MsgBox(
      ExpandConstant('{#AppName} đã được cài đặt sẵn. Cài đè phiên bản cũ?'),
      mbInformation, MB_YESNO);
    if V = IDYES then
    begin
      sUnInstallString := GetUninstallString();
      sUnInstallString := RemoveQuotes(sUnInstallString);
      Exec(ExpandConstant(sUnInstallString), '/SILENT /NORESTART /SUPPRESSMSGBOXES','', SW_HIDE, ewWaitUntilTerminated, iResultCode);
      Result := True;
    end
    else
      Result := False;
  end;
end;
