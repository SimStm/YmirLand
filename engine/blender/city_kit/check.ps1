# SPDX-License-Identifier: MIT
param([Parameter(Mandatory)][string]$Unity)
$ErrorActionPreference = "Stop"
$out = (Resolve-Path "$PSScriptRoot/../../../out/city-kit").Path
$project = "$out/UnityCheck"

function Invoke-CityEditor([string]$Arguments, [string]$Log) {
    $process = Start-Process -FilePath $Unity -WindowStyle Hidden -PassThru -Wait -ArgumentList (
        "-batchmode -quit $Arguments -logFile `"$out/$Log`""
    )
    if ($process.ExitCode -ne 0) { throw "Unity failed. See $out/$Log" }
}

if (!(Test-Path $project)) {
    Invoke-CityEditor "-createProject `"$project`"" "create.log"
}
if (!(Test-Path "$project/ProjectSettings/ProjectVersion.txt")) { throw "Invalid UnityCheck project" }
$assets = "$project/Assets"
New-Item -ItemType Directory -Force "$assets/Editor" | Out-Null
Copy-Item "$PSScriptRoot/CityCheck.cs" "$assets/Editor/"
$catalog = Get-Content "$out/kit.json" -Raw | ConvertFrom-Json
foreach ($style in ($catalog.modules.style | Sort-Object -Unique)) {
    if ($style -notmatch '^[a-z_]+$') { throw "Invalid style" }
    New-Item -ItemType Directory -Force "$assets/$style" | Out-Null
    Copy-Item "$out/$style/kit.fbx" "$assets/$style/"
}
Invoke-CityEditor "-projectPath `"$project`" -executeMethod CityCheck.Run" "unity.log"
$pass = Select-String "$out/unity.log" -Pattern "^CITY PASS .* 0 console errors"
if (!$pass) { throw "Missing success marker in unity.log" }
$pass.Line
