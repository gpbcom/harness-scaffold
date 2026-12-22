param([switch]$AddToPath)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Exit-Install([int]$Code, [string]$Cause, [string]$Action) {
    throw [InvalidOperationException]::new("$Code|$Cause|$Action")
}

function Save-Download([string]$Url, [string]$Path) {
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile $Path | Out-Null
    } catch {
        Exit-Install 1 "Could not download $Url." 'Check the network and the release settings, then run the installer again.'
    }
}

function Get-InstalledVersion([string]$Entry) {
    if (-not (Test-Path -LiteralPath $Entry -PathType Leaf)) { return '' }
    try {
        $text = (& $Entry --version 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -ne 0) { return '' }
        return $text
    } catch {
        return ''
    }
}

function Get-DirectoryKey([string]$Path) {
    return $Path.TrimEnd('\', '/').ToLowerInvariant()
}

$workRoot = $null
$staging = $null
$code = 0
try {
    if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
        $system = [string][Environment]::OSVersion.Platform
        Exit-Install 1 "This system is $system on $([Runtime.InteropServices.RuntimeInformation]::OSArchitecture), and install.ps1 supports windows-x86_64 only." 'Use install.sh on Linux and macOS.'
    }
    $arch = $env:PROCESSOR_ARCHITEW6432
    if ([string]::IsNullOrEmpty($arch)) { $arch = $env:PROCESSOR_ARCHITECTURE }
    if ($arch -ne 'AMD64') {
        Exit-Install 1 "This system is Windows on $arch, and the supported platform is windows-x86_64 only." 'Install on an x86_64 Windows machine.'
    }

    $requested = $env:HSCAFFOLD_VERSION
    if ([string]::IsNullOrEmpty($requested)) {
        $requested = ''
    } elseif ($requested -notmatch '^v?[0-9][0-9A-Za-z.+-]*$') {
        Exit-Install 2 "Invalid HSCAFFOLD_VERSION: '$requested'." 'Set it to a version such as 1.2.3 or v1.2.3, or leave it unset.'
    }
    $requested = $requested -replace '^v', ''
    $base = $env:HSCAFFOLD_DOWNLOAD_URL
    if ([string]::IsNullOrEmpty($base)) { $base = 'https://github.com/gpbcom/harness-scaffold/releases' }
    $base = $base.TrimEnd('/')
    if ($base -notmatch '^(https://|http://(127\.0\.0\.1|localhost)(:[0-9]+)?(/|$))') {
        Exit-Install 2 "Invalid HSCAFFOLD_DOWNLOAD_URL: '$base'." 'Set it to an https:// address, or leave it unset.'
    }
    $dir = $env:HSCAFFOLD_INSTALL_DIR
    if ([string]::IsNullOrEmpty($dir)) { $dir = Join-Path $env:LOCALAPPDATA 'Programs\hscaffold' }
    $dir = $dir.TrimEnd('\', '/')
    if ([string]::IsNullOrEmpty($dir) -or $dir -match '^[A-Za-z]:$') {
        Exit-Install 2 'Invalid HSCAFFOLD_INSTALL_DIR: it is the root of a drive.' 'Set it to a folder, or leave it unset.'
    }
    $dir = [IO.Path]::GetFullPath($dir).TrimEnd('\', '/')
    $root = [IO.Path]::GetPathRoot($dir)
    if ([string]::IsNullOrEmpty($dir) -or $dir -match '^[A-Za-z]:$' -or ($root -and $dir -ieq $root.TrimEnd('\', '/'))) {
        Exit-Install 2 'Invalid HSCAFFOLD_INSTALL_DIR: it is the root of a drive.' 'Set it to a folder, or leave it unset.'
    }

    if ($PSVersionTable.PSVersion.Major -lt 6) {
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    }
    $workRoot = Join-Path ([IO.Path]::GetTempPath()) ('hscaffold-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $workRoot | Out-Null

    if ($requested) { $release = "$base/download/v$requested" } else { $release = "$base/latest/download" }
    $sumsFile = Join-Path $workRoot 'SHA256SUMS'
    Save-Download "$release/SHA256SUMS" $sumsFile

    $name = ''
    $expected = ''
    $version = $requested
    foreach ($line in [IO.File]::ReadAllLines($sumsFile)) {
        $parts = $line.Trim() -split '\s+', 2
        if ($parts.Count -ne 2) { continue }
        $candidate = $parts[1].TrimStart('*')
        if ($candidate -notmatch '^hscaffold-(.+)-windows-x86_64\.zip$') { continue }
        if ($requested -and $Matches[1] -ne $requested) { continue }
        $name = $candidate
        $expected = $parts[0]
        $version = $Matches[1]
        break
    }
    if (-not $name) {
        Exit-Install 1 'No hscaffold-<version>-windows-x86_64.zip archive is listed in SHA256SUMS for this release.' 'Check HSCAFFOLD_VERSION and HSCAFFOLD_DOWNLOAD_URL, or use another release.'
    }

    $entry = Join-Path $dir 'hscaffold.exe'
    if ((Get-InstalledVersion $entry).Contains($version)) {
        Write-Output "hscaffold $version is already installed in $entry."
        Write-Output 'Nothing to do.'
    } else {
        $archive = Join-Path $workRoot $name
        Save-Download "$release/$name" $archive
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash
        if ($actual -ine $expected) {
            Exit-Install 1 "The checksum of $name does not match: expected $expected, computed $actual." 'Run the installer again, and report the release if it fails again.'
        }

        $parent = Split-Path -Parent $dir
        if ($parent -and -not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
        $staging = $dir + '.staging-' + [Guid]::NewGuid().ToString('N')
        $unpacked = Join-Path $staging 'unpacked'
        $aside = Join-Path $staging 'previous'
        New-Item -ItemType Directory -Path $aside | Out-Null
        Expand-Archive -LiteralPath $archive -DestinationPath $unpacked
        $top = @(Get-ChildItem -LiteralPath $unpacked -Directory)
        if ($top.Count -ne 1) {
            Exit-Install 1 "The archive $name does not hold one top folder." 'Report the release, which is damaged.'
        }
        if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
        $incoming = @(Get-ChildItem -LiteralPath $top[0].FullName -Force)
        $moved = @()
        $placed = @()
        try {
            foreach ($item in $incoming) {
                $current = Join-Path $dir $item.Name
                if (Test-Path -LiteralPath $current) {
                    Move-Item -LiteralPath $current -Destination $aside
                    $moved += $item.Name
                }
            }
            foreach ($item in $incoming) {
                Move-Item -LiteralPath $item.FullName -Destination $dir
                $placed += $item.Name
            }
        } catch {
            foreach ($name in $placed) { Remove-Item -LiteralPath (Join-Path $dir $name) -Recurse -Force }
            foreach ($leftover in $moved) { Move-Item -LiteralPath (Join-Path $aside $leftover) -Destination $dir }
            Exit-Install 1 "Could not replace the content of $dir." 'Close any running hscaffold and run the installer again.'
        }
        $output = Get-InstalledVersion $entry
        if (-not $output) {
            Exit-Install 1 "The installed $entry did not report its version." 'Run the installer again, or report the release.'
        }
        Write-Output "Installed hscaffold $version in $entry."
        Write-Output $output
    }

    $key = Get-DirectoryKey $dir
    $onPath = @($env:Path -split ';' | Where-Object { $_ } | ForEach-Object { Get-DirectoryKey $_ }) -contains $key
    if (-not $onPath) {
        Write-Output ('$env:Path = "' + $dir + ';" + $env:Path')
    }
    if ($AddToPath) {
        $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
        if ($null -eq $userPath) { $userPath = '' }
        $inUser = @($userPath -split ';' | Where-Object { $_ } | ForEach-Object { Get-DirectoryKey $_ }) -contains $key
        if (-not $inUser) {
            $joined = (@($userPath.TrimEnd(';')) + $dir | Where-Object { $_ }) -join ';'
            [Environment]::SetEnvironmentVariable('Path', $joined, 'User')
        }
    }
} catch {
    $text = $_.Exception.Message
    if ($text -match '^([12])\|([^|]*)\|(.*)$') {
        $code = [int]$Matches[1]
        [Console]::Error.WriteLine($Matches[2])
        [Console]::Error.WriteLine($Matches[3])
    } else {
        $code = 1
        [Console]::Error.WriteLine("The installation failed: $text")
        [Console]::Error.WriteLine('Run the installer again, and report the problem if it persists.')
    }
} finally {
    foreach ($folder in @($workRoot, $staging)) {
        if ($folder -and (Test-Path -LiteralPath $folder)) { Remove-Item -LiteralPath $folder -Recurse -Force -ErrorAction SilentlyContinue }
    }
}
exit $code
