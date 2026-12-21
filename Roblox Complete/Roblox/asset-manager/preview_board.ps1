param([int]$Start = 1,[int]$End = 44,[int]$Cols = 5,[int]$Width = 240,[switch]$Stage)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = Split-Path $PSScriptRoot
$folder = Join-Path $root 'Asset Library/Previews/v01'
$batch = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'preview-batch-01.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if ($Stage) {
    # Three original camera proofs from verify_stage_v5.py, in flight order.
    $strip = [Drawing.Bitmap]::new(494,288)
    $g = [Drawing.Graphics]::FromImage($strip)
    $g.Clear([Drawing.Color]::FromArgb(28,37,52))
    $x = 0
    foreach ($frame in '0034','0078','0146') {
        $im = [Drawing.Image]::FromFile((Join-Path $root "Campus Animation/_Work/nixon_finals/retake_probes/stage-v5/$frame.png"))
        $g.DrawImageUnscaled($im,$x,0)
        $im.Dispose()
        $x += 166
    }
    $strip.Save((Join-Path $folder '30.png'),[Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $strip.Dispose()
}
$height = $Width+48
$board = [Drawing.Bitmap]::new($Cols*$Width,[Math]::Ceiling(($End-$Start+1)/$Cols)*$height)
$g = [Drawing.Graphics]::FromImage($board)
$g.Clear([Drawing.Color]::FromArgb(233,238,244))
$g.InterpolationMode = 'HighQualityBicubic'
$g.TextRenderingHint = 'AntiAliasGridFit'
$font = [Drawing.Font]::new('Segoe UI',10,[Drawing.FontStyle]::Bold)
$small = [Drawing.Font]::new('Segoe UI',9)
foreach ($item in $batch) {
    $n = $item.i
    if ($n -lt $Start -or $n -gt $End) {continue}
    $path = Join-Path $folder ('{0:D2}.png' -f $n)
    if (!(Test-Path -LiteralPath $path)) {continue}
    $x = (($n-$Start) % $Cols)*$Width
    $y = [Math]::Floor(($n-$Start)/$Cols)*$height
    $im = [Drawing.Image]::FromFile($path)
    $scale = ($Width-10)/[Math]::Max($im.Width,$im.Height)
    $w = [int]($im.Width*$scale)
    $h = [int]($im.Height*$scale)
    $g.DrawImage($im,[int]($x+($Width-$w)/2),[int]($y+($Width-$h)/2),$w,$h)
    $im.Dispose()
    $g.FillRectangle([Drawing.Brushes]::White,[int]$x+2,[int]$y+$Width,$Width-4,45)
    $label = '{0:D2}  {1}' -f $n,$item.name
    $face = if ($g.MeasureString($label,$font).Width -gt ($Width-15)) {$small} else {$font}
    $g.DrawString($label,$face,[Drawing.Brushes]::MidnightBlue,$x+9,$y+$Width+4)
    $g.DrawString(($item.profile+'   /   '+$item.status),$small,[Drawing.Brushes]::SlateGray,$x+10,$y+$Width+22)
}
$board.Save((Join-Path $folder "Board-$Start-$End.png"),[Drawing.Imaging.ImageFormat]::Png)
$font.Dispose()
$small.Dispose()
$g.Dispose()
$board.Dispose()
