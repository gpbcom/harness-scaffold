param([Parameter(Mandatory = $true)][string]$Folder)

$sums = Join-Path $Folder 'SHA256SUMS'
if (-not (Test-Path -LiteralPath $sums -PathType Leaf)) {
    exit 2
}
$failed = $false
foreach ($line in [System.IO.File]::ReadAllLines($sums)) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    $parts = $line -split '\s+', 2
    $expected = $parts[0]
    $name = $parts[1].TrimStart('*')
    $file = Join-Path $Folder $name
    $ok = $false
    if (Test-Path -LiteralPath $file -PathType Leaf) {
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash
        $ok = $actual -ieq $expected
    }
    if ($ok) {
        Write-Output "${name}: OK"
    } else {
        Write-Output "${name}: FAILED"
        $failed = $true
    }
}
if ($failed) { exit 1 }
exit 0
