# Map research and review. Uses the same local Python choices as AssetTools.ps1.
$ErrorActionPreference = 'Stop'
$runtime = Join-Path $HOME 'AppData\Local\uv\python\cpython-3.15.2-windows-x86_64-none\python.exe'
if (-not (Test-Path -LiteralPath $runtime -PathType Leaf)) {
    $runtime = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 4.2\4.2\python\bin\python.exe'
    if (-not (Test-Path -LiteralPath $runtime -PathType Leaf)) {
        $runtime = (Get-Command python -CommandType Application -ErrorAction Stop).Source
    }
}
$tools = Join-Path $PSScriptRoot 'world-builder\scripts'
if ($args.Count -eq 1 -and $args[0] -eq 'test') {
    & $runtime -I -B -X utf8 -m unittest discover -s $tools -p 'test_*.py'
} else {
    & $runtime -I -B -X utf8 (Join-Path $tools 'world.py') @args
}
exit $LASTEXITCODE
