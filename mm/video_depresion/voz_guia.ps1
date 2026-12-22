# Voz guía PROVISIONAL (síntesis de Windows, es-ES) solo para medir tiempos del video de prueba.
# No es la locución final. El texto es el de guion.yaml (L1 a L5). Escribe cache/voz/L*.wav (48 kHz, 16 bit, mono).
# Uso:  powershell -NoProfile -File voz_guia.ps1
Add-Type -AssemblyName System.Speech
$dir = Join-Path $PSScriptRoot "cache\voz"
New-Item -ItemType Directory -Force $dir | Out-Null
$lineas = [ordered]@{
  "L1" = "La depresión no es solo estar triste."
  "L2" = "A veces se siente como un perro enorme que se instala a tu lado."
  "L3" = "Pesa. Quita energía, sueño y ganas, y hace que todo cueste más."
  "L4" = "No es debilidad ni falta de voluntad. Es un problema de salud, y tiene tratamiento."
  "L5" = "Hablarlo con alguien de confianza, o con un profesional, ayuda a repartir el peso."
}
foreach ($k in $lineas.Keys) {
  $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $s.SelectVoice("Microsoft Helena Desktop")
  $s.Rate = -1
  $fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(48000,
    [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
  $s.SetOutputToWaveFile((Join-Path $dir "$k.wav"), $fmt)
  $s.Speak($lineas[$k])
  $s.Dispose()
}
Get-ChildItem $dir -Filter "L*.wav" | Select-Object Name, Length
