param([string]$BrowserIds, [string]$Folder)
$ids = [int[]]($BrowserIds.Split(","))
$file = Join-Path $Folder "rss.csv"
"timestamp,working_set_bytes" | Set-Content -LiteralPath $file
$tracked = Get-Process -Id $ids -ErrorAction SilentlyContinue
$stop = Join-Path $Folder "stop"
while (![IO.File]::Exists($stop)) {
    $rss = 0L
    foreach ($process in $tracked) {
        try {
            $process.Refresh()
            if (!$process.HasExited) { $rss += $process.WorkingSet64 }
        } catch [InvalidOperationException] { continue }
    }
    if (!$rss) { break }
    [IO.File]::AppendAllText($file, "$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()),$rss`n")
    Start-Sleep -Milliseconds 75
}
