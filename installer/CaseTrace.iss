; Makes the Windows installer. Run build.ps1, which prepares images.tar first.
#define Version "1.4.0"
#define Shell "{sys}\WindowsPowerShell\v1.0\powershell.exe"
; Quotes are written twice inside the entries below, but only once in [Code].
#define Script "-NoProfile -ExecutionPolicy Bypass -File """"{app}\casetrace.ps1"""""
#define ScriptInCode StringChange(Script, """""", """")

[Setup]
AppId={{7C0B1E5E-5D0B-4C0E-9B5B-CA5E7ACE0001}
AppName=CaseTrace
AppVersion={#Version}
DefaultDirName={localappdata}\Programs\CaseTrace
DefaultGroupName=CaseTrace
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputBaseFilename=CaseTrace-Setup-{#Version}
WizardStyle=modern

[Files]
Source: "casetrace.ps1"; DestDir: "{app}"
Source: "docker-compose.yml"; DestDir: "{app}"
Source: "build\images.tar"; DestDir: "{app}"; Flags: nocompression

[Icons]
Name: "{group}\CaseTrace"; Filename: "{#Shell}"; Parameters: "{#Script} open"
Name: "{group}\Create administrator"; Filename: "{#Shell}"; Parameters: "{#Script} admin"
Name: "{group}\Show emails"; Filename: "{#Shell}"; Parameters: "{#Script} emails"
Name: "{group}\Stop CaseTrace"; Filename: "{#Shell}"; Parameters: "{#Script} stop"
Name: "{group}\Uninstall CaseTrace"; Filename: "{uninstallexe}"
Name: "{userdesktop}\CaseTrace"; Filename: "{#Shell}"; Parameters: "{#Script} open"

[Run]
Filename: "{#Shell}"; Parameters: "{#Script} admin"; Description: "Create an administrator"; Flags: postinstall nowait skipifsilent; Check: SetupWorked
Filename: "{#Shell}"; Parameters: "{#Script} open"; Description: "Open CaseTrace"; Flags: postinstall nowait skipifsilent; Check: SetupWorked

[UninstallRun]
Filename: "{#Shell}"; Parameters: "{#Script} uninstall"; RunOnceId: "StopCaseTrace"

[Code]
var
  Failed: Boolean;

function SetupWorked: Boolean;
begin
  Result := not Failed;
end;

function InitializeSetup: Boolean;
begin
  Result := FileExists(ExpandConstant('{commonpf64}\Docker\Docker\Docker Desktop.exe'));
  if not Result then
    SuppressibleMsgBox('CaseTrace needs Docker Desktop. Install it from docker.com, then run this setup again.', mbError, MB_OK, IDOK);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Code: Integer;
begin
  if CurStep <> ssPostInstall then
    exit;
  WizardForm.StatusLabel.Caption := 'Preparing the database. This can take some minutes.';
  Failed := not Exec(ExpandConstant('{#Shell}'), ExpandConstant('{#ScriptInCode} install'), '', SW_SHOW, ewWaitUntilTerminated, Code) or (Code <> 0);
  if Failed then
    SuppressibleMsgBox(ExpandConstant('CaseTrace could not be prepared. See {app}\install.log.'), mbError, MB_OK, IDOK);
end;

function GetCustomSetupExitCode: Integer;
begin
  if Failed then Result := 1 else Result := 0;
end;
