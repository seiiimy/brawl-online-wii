# Compile the unmodified launcher PNG and a small UI text atlas.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dir=Join-Path $PSScriptRoot 'build'
[IO.Directory]::CreateDirectory($dir) | Out-Null
$png=[Drawing.Bitmap]::new("$PSScriptRoot\..\companion\logo.png")
$out=[IO.StreamWriter]::new("$dir\ui_data.h")
$out.WriteLine('static const unsigned char pixels[]={')
for($y=0;$y -lt 96;$y++){
    for($x=0;$x -lt 96;$x++){
        $p=$png.GetPixel($x,$y)
        $out.Write("$($p.R),$($p.G),$($p.B),$($p.A),")
    }
    $out.WriteLine()
}
$png.Dispose()
$out.WriteLine('}; static const unsigned char glyphs[][25*30+1]={')
$bmp=[Drawing.Bitmap]::new(25,30)
$graphics=[Drawing.Graphics]::FromImage($bmp)
$graphics.TextRenderingHint='AntiAliasGridFit'
$format=[Drawing.StringFormat]::GenericTypographic
$format.FormatFlags=$format.FormatFlags -bor [Drawing.StringFormatFlags]::MeasureTrailingSpaces
foreach($size in 15,21){
    $font=[Drawing.Font]::new('Segoe UI',$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
    foreach($code in 32..126){
        $ch=[string][char]$code
        $graphics.Clear([Drawing.Color]::Black)
        $graphics.DrawString($ch,$font,[Drawing.Brushes]::White,[Drawing.PointF]::new(1,0),$format)
        $width=[int][Math]::Round($graphics.MeasureString($ch,$font,100,$format).Width)
        $out.Write("{$width,")
        for($y=0;$y -lt 30;$y++){
            for($x=0;$x -lt 25;$x++){ $out.Write("$($bmp.GetPixel($x,$y).R),") }
        }
        $out.WriteLine('},')
    }
    $font.Dispose()
}
$graphics.Dispose()
$bmp.Dispose()
$out.WriteLine('};')
$out.Dispose()
