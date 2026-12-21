# Local discovery and production checks run separately from the Blender tools.
$ErrorActionPreference = 'Stop'
$commands = @{
    audit = 'game-asset-workflow\scripts\audit.py'
    retopo = 'game-asset-workflow\scripts\retopo.py'
    guides = 'uv-guided-texturing\scripts\guides.py'
    library = 'blender-asset-library\scripts\library.py'
}
if ($args.Count -eq 0 -or $args[0] -in @('help', '--help', '-h')) {
    Write-Output @'
3D asset manager

  .\AssetTools.ps1 find "Nixon"
  .\AssetTools.ps1 find --genshin --json
  .\AssetTools.ps1 find --genshin "stone lantern"
  .\AssetTools.ps1 check --project harbour "Nixon" "Azhdaha"
  .\AssetTools.ps1 check --project red-tide "Nixon" "Girl" "Vorath"
  .\AssetTools.ps1 check --shot ".\Campus Animation\_Packages\jr_studio\engine\shots\F03.json"
  .\AssetTools.ps1 status
  .\AssetTools.ps1 scan
  .\AssetTools.ps1 catalog
  .\AssetTools.ps1 test

Blender asset tools

  .\AssetTools.ps1 audit   --input .\model.fbx --report .\check.json
  .\AssetTools.ps1 retopo  --input .\sculpt.glb --output .\starter.blend --mirror
  .\AssetTools.ps1 guides  --input .\prop.blend --object Crate --out .\maps
  .\AssetTools.ps1 library .\model.fbx --library .\Library --name Dragon --catalog Characters/Creatures

Add --help after any command for its options. Use fresh output names.
Set ASSET_TOOLS_BLENDER to override the Blender 4.2 executable path.
'@
    return
}
$action = [string] $args[0]
if ($action -in @('find','check','status','scan','catalog','test')) {
    $runtime = Join-Path $HOME 'AppData\Local\uv\python\cpython-3.15.2-windows-x86_64-none\python.exe'
    if (-not (Test-Path -LiteralPath $runtime -PathType Leaf)) {
        $runtime = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 4.2\4.2\python\bin\python.exe'
    }
    if ($action -eq 'test') {
        $suite = Join-Path $PSScriptRoot 'asset-manager'
        & $runtime -I -B -X utf8 -m unittest discover -s $suite
        exit $LASTEXITCODE
    }
    $manager = Join-Path $PSScriptRoot 'asset-manager\manage.py'
    & $runtime -I -B -X utf8 $manager @args
    exit $LASTEXITCODE
}
if (-not $commands.ContainsKey($action)) {
    throw "Unknown command '$action'. Run AssetTools.ps1 help for available commands."
}
$tool = Join-Path $PSScriptRoot $commands[$action]
if (-not (Test-Path -LiteralPath $tool -PathType Leaf)) { throw "Missing tool $tool" }
$blender = $env:ASSET_TOOLS_BLENDER
if (-not $blender) {
    $blender = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 4.2\blender.exe'
    if (-not (Test-Path -LiteralPath $blender -PathType Leaf)) {
        $blender = (Get-Command blender.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
    }
}
if (-not (Test-Path -LiteralPath $blender -PathType Leaf)) {
    throw 'Set ASSET_TOOLS_BLENDER to the installed Blender executable.'
}
$parameters = @($args | Select-Object -Skip 1)
if (-not $parameters.Count) { $parameters = @('--help') }
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python $tool -- @parameters
if ($LASTEXITCODE -ne 0) { throw "Blender $action failed with exit code $LASTEXITCODE. Check the output above." }
