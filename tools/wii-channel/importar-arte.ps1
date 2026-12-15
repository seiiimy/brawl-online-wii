$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
foreach($w in 242,98){
  $height=if($w -eq 242){142}else{58}
  $bmp=[Drawing.Bitmap]::new("$PSScriptRoot\art\$w.png")
  $raw=[IO.MemoryStream]::new()
  try {
    if($bmp.Width -ne $w -or $bmp.Height -ne $height){throw "Dimensiones incorrectas: $w.png"}
    for($y=0;$y -lt $height;$y++){
      for($x=0;$x -lt $w;$x++){
        $px=$bmp.GetPixel($x,$y)
        foreach($v in $px.A,$px.R,$px.G,$px.B){$raw.WriteByte($v)}
      }
    }
    [IO.File]::WriteAllBytes("$PSScriptRoot\art\$w.raw",$raw.ToArray())
  } finally { $raw.Dispose(); $bmp.Dispose() }
}
