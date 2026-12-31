[CmdletBinding(DefaultParameterSetName='Matrix', PositionalBinding=$false)]
param(
    [Parameter(ParameterSetName='Unit', Mandatory)]
    [ValidatePattern('^test_[a-zA-Z0-9_]+[.]py$')]
    [string[]]$Unit,
    [Parameter(ParameterSetName='Matrix', Position=0)]
    [ValidateSet('schnell', 'voll')]
    [string]$Modus = 'schnell',
    [Parameter(ParameterSetName='Matrix', Position=1)]
    [Parameter(ParameterSetName='Unit')]
    [string]$Python = 'python',
    [Parameter(ParameterSetName='Matrix', Position=2)]
    [string]$Protokoll = ''
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
if ($PSCmdlet.ParameterSetName -eq 'Unit') {
    # Local selection only. Matrix and delivery commands keep their own gates.
    $directory = Join-Path $repositoryRoot 'tests\unit'
    $seen = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($name in $Unit) {
        if (-not $seen.Add($name)) { continue }
        $file = Get-Item -LiteralPath (Join-Path $directory $name) -ErrorAction Stop
        if ($file.Name -cne $name -or $file.PSIsContainer) { throw "Ungültige Testdatei $name" }
        Write-Host "Lokaler Unit-Test $name"
        & $Python -B -m unittest discover -s $directory -p $name
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    exit 0
}
$testFile = Join-Path $repositoryRoot 'tests\tools\pruefen.py'
$testArguments = @($testFile, '--modus', $Modus)
if ($Protokoll) {
    $testArguments += @('--protokoll', $Protokoll)
}
& $Python @testArguments
exit $LASTEXITCODE
