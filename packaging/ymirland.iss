; Windows installer of YmirLand (Inno Setup 6), made by the release workflow from the PyInstaller folder:
;
;   iscc /DAppVersion=0.1.0 /DSourceDir=dist\ymirland /DPreviewDir=build\preview /DOutputDir=release packaging\ymirland.iss
;
; It installs for the current user by default (no administrator needed; the first page offers "all users"),
; adds YmirLand to the Start menu (and, if ticked, the desktop), puts ymirland-cli on the PATH (ticked by
; default: the user PATH, or the system PATH for an all-users install; the uninstaller takes it out again), and
; ties .ymirland files to it (ticked by default: double click, icon and, with PreviewDir, their picture in Explorer), and
; registers an uninstaller. A newer version installs over the old one (same AppId). Terrains, exports and settings live outside the program folder and are
; never touched by install or uninstall. Design: knowledge/product/desktop-release.md.

#ifndef AppVersion
  #error Pass /DAppVersion=X.Y.Z
#endif
#ifndef SourceDir
  #define SourceDir "..\dist\ymirland"
#endif
#ifndef OutputDir
  #define OutputDir "..\release"
#endif

; The class of packaging/preview/ymirland_preview.cpp; the first brace is doubled, as Inno Setup asks.
#define PreviewId "{{7E0D6B0B-9C0E-4E5C-9A55-3B1B7A3A4F21}"

[Setup]
; Never change AppId: Windows uses it to find the installed YmirLand on upgrade and uninstall.
AppId={{12C37207-0115-42E6-8D4A-6F76CC5A1A6A}
AppName=YmirLand
AppVersion={#AppVersion}
AppVerName=YmirLand {#AppVersion}
AppPublisher=Lucas Sims (SIMSDEV)
AppPublisherURL=https://forge.sims.dev.br/ymirland/
AppSupportURL=https://forge.sims.dev.br/ymirland/
AppUpdatesURL=https://forge.sims.dev.br/ymirland/
VersionInfoVersion={#AppVersion}
DefaultDirName={autopf}\YmirLand
DefaultGroupName=YmirLand
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename=ymirland-{#AppVersion}-windows-x64-setup
SetupIconFile=ymirland.ico
UninstallDisplayIcon={app}\ymirland.exe
UninstallDisplayName=YmirLand
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
; the PATH task: running programs and new terminals see the change without signing out
ChangesEnvironment=yes
; the .ymirland file type: Explorer reloads icons and thumbnails
ChangesAssociations=yes

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[CustomMessages]
en.CommandLine=Command line:
ptbr.CommandLine=Linha de comando:
en.AddToPath=Add ymirland-cli to the PATH (use it from any terminal)
ptbr.AddToPath=Colocar o ymirland-cli no PATH (usar de qualquer terminal)

en.ProjectFile=YmirLand project
ptbr.ProjectFile=Projeto do YmirLand
en.Files=Project files:
ptbr.Files=Arquivos de projeto:
en.Associate=Open .ymirland files with YmirLand and show their picture in Explorer
ptbr.Associate=Abrir arquivos .ymirland com o YmirLand e mostrar a imagem deles no Explorer

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "addtopath"; Description: "{cm:AddToPath}"; GroupDescription: "{cm:CommandLine}"

Name: "associate"; Description: "{cm:Associate}"; GroupDescription: "{cm:Files}"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
#ifdef PreviewDir
; Explorer may hold the previous one: it is then replaced at the next restart.
Source: "{#PreviewDir}\ymirland_preview.dll"; DestDir: "{app}"; Flags: ignoreversion restartreplace uninsrestartdelete

[Registry]
; The preview handler (packaging/preview) runs in Windows' isolated process; per user or for all, as the install.
Root: HKA; Subkey: "Software\Classes\CLSID\{#PreviewId}"; ValueType: string; ValueData: "YmirLand thumbnails"; Flags: uninsdeletekey; Tasks: associate
Root: HKA; Subkey: "Software\Classes\CLSID\{#PreviewId}\InprocServer32"; ValueType: string; ValueData: "{app}\ymirland_preview.dll"; Tasks: associate
Root: HKA; Subkey: "Software\Classes\CLSID\{#PreviewId}\InprocServer32"; ValueType: string; ValueName: "ThreadingModel"; ValueData: "Apartment"; Tasks: associate
Root: HKA; Subkey: "Software\Classes\YmirLand.Project\ShellEx\{{e357fccd-a995-4576-b01f-234630154e96}"; ValueType: string; ValueData: "{#PreviewId}"; Flags: uninsdeletekey; Tasks: associate
#endif

[Registry]
Root: HKA; Subkey: "Software\Classes\.ymirland"; ValueType: string; ValueData: "YmirLand.Project"; Flags: uninsdeletevalue; Tasks: associate
Root: HKA; Subkey: "Software\Classes\.ymirland\OpenWithProgids"; ValueType: string; ValueName: "YmirLand.Project"; ValueData: ""; Flags: uninsdeletevalue uninsdeletekeyifempty; Tasks: associate
Root: HKA; Subkey: "Software\Classes\YmirLand.Project"; ValueType: string; ValueData: "{cm:ProjectFile}"; Flags: uninsdeletekey; Tasks: associate
Root: HKA; Subkey: "Software\Classes\YmirLand.Project\DefaultIcon"; ValueType: string; ValueData: "{app}\ymirland.exe,0"; Tasks: associate
Root: HKA; Subkey: "Software\Classes\YmirLand.Project\shell\open\command"; ValueType: string; ValueData: """{app}\ymirland.exe"" ""%1"""; Tasks: associate

[InstallDelete]
; An upgrade replaces the bundled files instead of mixing two versions' libraries.
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{autoprograms}\YmirLand"; Filename: "{app}\ymirland.exe"
Name: "{autodesktop}\YmirLand"; Filename: "{app}\ymirland.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ymirland.exe"; Description: "{cm:LaunchProgram,YmirLand}"; Flags: nowait postinstall skipifsilent

[Code]
// The PATH entry is the install folder ({app}), in the user's environment for a per-user install and in the
// system's for an all-users one. It is added once, kept on upgrade while the task stays ticked, and removed when
// the task is unticked on upgrade or YmirLand is uninstalled.
function EnvRoot: Integer;
begin
  if IsAdminInstallMode then Result := HKEY_LOCAL_MACHINE else Result := HKEY_CURRENT_USER;
end;

function EnvKey: String;
begin
  if IsAdminInstallMode then
    Result := 'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'
  else
    Result := 'Environment';
end;

function SameDir(A, B: String): Boolean;
begin
  Result := CompareText(RemoveBackslashUnlessRoot(Trim(A)), RemoveBackslashUnlessRoot(Trim(B))) = 0;
end;

// The PATH without Dir; Found says whether Dir was in it.
function PathWithout(Paths, Dir: String; var Found: Boolean): String;
var
  Rest, Item: String;
  P: Integer;
begin
  Result := '';
  Found := False;
  Rest := Paths + ';';
  while Rest <> '' do begin
    P := Pos(';', Rest);
    Item := Copy(Rest, 1, P - 1);
    Delete(Rest, 1, P);
    if Item <> '' then begin
      if SameDir(Item, Dir) then
        Found := True
      else begin
        if Result <> '' then Result := Result + ';';
        Result := Result + Item;
      end;
    end;
  end;
end;

procedure AddToPath(Dir: String);
var
  Paths: String;
  Found: Boolean;
begin
  if not RegQueryStringValue(EnvRoot, EnvKey, 'Path', Paths) then Paths := '';
  PathWithout(Paths, Dir, Found);
  if Found then exit;
  if (Paths <> '') and (Paths[Length(Paths)] <> ';') then Paths := Paths + ';';
  RegWriteExpandStringValue(EnvRoot, EnvKey, 'Path', Paths + Dir);
end;

procedure RemoveFromPath(Dir: String);
var
  Paths, Kept: String;
  Found: Boolean;
begin
  if not RegQueryStringValue(EnvRoot, EnvKey, 'Path', Paths) then exit;
  Kept := PathWithout(Paths, Dir, Found);
  if Found then RegWriteExpandStringValue(EnvRoot, EnvKey, 'Path', Kept);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then begin
    if WizardIsTaskSelected('addtopath') then
      AddToPath(ExpandConstant('{app}'))
    else
      RemoveFromPath(ExpandConstant('{app}'));
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then RemoveFromPath(ExpandConstant('{app}'));
end;
