# Assemble the verified PNG renders into a printable contact sheet. Requires Windows PowerShell or PowerShell 7 on Windows.
param([switch]$Partial)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$rows = (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'genshin.json') -Raw -Encoding UTF8 | ConvertFrom-Json).listings
$folder = Join-Path (Split-Path $PSScriptRoot -Parent) 'Asset Library/Genshin Impact/Previews'
$items = @(
    foreach ($row in $rows) {
        $number = $row.url.TrimEnd('/').Split('/')[-1]
        $file = Join-Path $folder "$number.png"
        if (Test-Path -LiteralPath $file -PathType Leaf) {
            [pscustomobject]@{Number=$number; Path=$file; Section=$row.section; Name=$row.name}
        } elseif (!$Partial) { throw "Missing model render $number" }
    }
)
if (!$items.Count) { throw 'Generate the preview PNGs with preview_genshin.py first.' }
$columns = 5
$rowCount = [int][Math]::Ceiling($items.Count / $columns)
$width = 1880
$height = 158 + 400 * $rowCount + 68
$canvas = [System.Drawing.Bitmap]::new($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($canvas)
$graphics.SmoothingMode = 'AntiAlias'
$graphics.InterpolationMode = 'HighQualityBicubic'
$graphics.PixelOffsetMode = 'HighQuality'
$graphics.TextRenderingHint = 'AntiAliasGridFit'
$disposables = [System.Collections.Generic.List[IDisposable]]::new()

function New-IndexBrush([string]$Hex) {
    $brush = [System.Drawing.SolidBrush]::new([System.Drawing.ColorTranslator]::FromHtml($Hex))
    $disposables.Add($brush)
    return $brush
}
function New-IndexFont([string]$Typeface, [int]$Size) {
    $font = [System.Drawing.Font]::new($Typeface,$Size,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
    $disposables.Add($font)
    return $font
}
function Write-IndexLabel([string]$Caption,$Font,$Brush,[int]$X,[int]$Y,[switch]$Right) {
    if ($Right) { $X -= [int]$graphics.MeasureString($Caption,$Font).Width }
    $graphics.DrawString($Caption,$Font,$Brush,[float]$X,[float]$Y)
}

try {
    $paper = New-IndexBrush '#F7F4EC'
    $ink = New-IndexBrush '#172C3B'
    $teal = New-IndexBrush '#176E6D'
    $muted = New-IndexBrush '#475F69'
    $rule = New-IndexBrush '#BFC8C2'
    $gold = New-IndexBrush '#B38C4F'
    $small = New-IndexFont 'Segoe UI Semibold' 16
    $medium = New-IndexFont 'Segoe UI' 19
    $title = New-IndexFont 'Georgia' 62
    $name = New-IndexFont 'Segoe UI Semibold' 23
    $numberFont = New-IndexFont 'Consolas' 18
    $graphics.Clear($paper.Color)
    Write-IndexLabel '3D ASSET LIBRARY    /    THE MODELS RESOURCE' $small $teal 44 23
    Write-IndexLabel 'Genshin Impact' $title $ink 39 47
    $count = $items.Count
    $categories = ($items.Section | Sort-Object -Unique).Count
    Write-IndexLabel "$count MODEL SETS    /    $categories CATEGORIES" $small $teal 1837 42 -Right
    Write-IndexLabel 'PC edition     /     Source models submitted by Adverse56' $medium $muted 1838 79 -Right
    $graphics.FillRectangle($rule,45,134,1790,1)
    $graphics.FillRectangle($gold,45,133,130,3)
    $splits = @{
        '612947'=@('Bamboo Outdoor','Tea Table')
        '614341'=@('Birch Main Courtyard','Gate')
        '611671'=@('Bountiful Harvest','Fruit Cart')
        '615914'=@('Four Corners Lantern','Amity From Afar')
        '615915'=@('Stone Lantern',"Fudoumyou's Light")
        '615080'=@("Angel's Share",'Exterior')
        '609576'=@('Dawn Winery Manor','Exterior')
        '615256'=@('Favonius Cathedral','Exterior')
    }
    for ($i=0; $i -lt $items.Count; $i++) {
        $item=$items[$i]
        $x = 45 + ($i % $columns)*362
        $y = 158 + [int][Math]::Floor($i / $columns)*400
        $block=[System.Drawing.Rectangle]::new($x,$y,342,278)
        $sky = [System.Drawing.ColorTranslator]::FromHtml('#E3EBEC')
        $base = [System.Drawing.ColorTranslator]::FromHtml('#BDCDCF')
        if ($item.Number -in @('606769','588322')) {
            $sky=[System.Drawing.ColorTranslator]::FromHtml('#9DB9C0')
            $base=[System.Drawing.ColorTranslator]::FromHtml('#738F9A')
        }
        $bg = [System.Drawing.Drawing2D.LinearGradientBrush]::new($block,$sky,$base,90.0)
        $img = [System.Drawing.Image]::FromFile($item.Path)
        try {
            $graphics.FillRectangle($bg,$block)
            $graphics.DrawImage($img,[System.Drawing.Rectangle]::new(($x+29),($y-3),284,284))
        } finally {
            $img.Dispose()
            $bg.Dispose()
        }
        Write-IndexLabel $item.Section.ToUpperInvariant() $small $teal ($x-2) ($y+288)
        Write-IndexLabel $item.Number $numberFont $muted ($x+345) ($y+289) -Right
        $parts = @($item.Name)
        if ($splits.ContainsKey($item.Number)) { $parts = $splits[$item.Number] }
        Write-IndexLabel $parts[0] $name $ink ($x-3) ($y+312)
        if ($parts.Count -gt 1) {
            Write-IndexLabel $parts[1] $name $ink ($x-3) ($y+339)
        }
    }
    $graphics.FillRectangle($rule,45,($height-64),1790,1)
    Write-IndexLabel 'FBX previews in neutral lighting. Open the matching ID for alternate meshes and textures.' $medium $muted 42 ($height-48)
    Write-IndexLabel 'NONCOMMERCIAL REVIEW' $small $teal 1838 ($height-46) -Right
    $out = Join-Path $folder 'Index.jpg'
    $codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object {$_.MimeType -eq 'image/jpeg'}
    $parameters=[Drawing.Imaging.EncoderParameters]::new(1)
    $parameters.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]95)
    $disposables.Add($parameters)
    $canvas.Save($out,$codec,$parameters)
    Write-Output "Saved $count renders to $out"
} finally {
    foreach ($object in $disposables) { $object.Dispose() }
    $graphics.Dispose()
    $canvas.Dispose()
}
