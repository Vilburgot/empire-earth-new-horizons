param(
    [Parameter(Mandatory)][string]$Plan,
    [Parameter(Mandatory)][string]$Output,
    [Parameter(Mandatory)][string]$Voice
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speech = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $speech.SelectVoice($Voice)
    if ($speech.Voice.Gender -ne 'Female' -or $speech.Voice.Culture.Name -ne 'en-US') {
        throw "Expected a US English female voice, received $($speech.Voice.Name)."
    }
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(22050, 'Sixteen', 'Mono')
    foreach ($line in (Get-Content -Raw -LiteralPath $Plan | ConvertFrom-Json)) {
        $speech.Rate = [int]($line.index % 5) - 2
        $pitch = [int]($line.index % 5) - 2
        $text = [System.Security.SecurityElement]::Escape($line.text)
        $ssml = '<speak version="1.0" xml:lang="en-US" xmlns="http://www.w3.org/2001/10/synthesis"><prosody pitch="{0:+0;-0;0}st">{1}</prosody></speak>' -f $pitch,$text
        $speech.SetOutputToWaveFile((Join-Path $Output $line.file), $format)
        $speech.SpeakSsml($ssml)
        $speech.SetOutputToNull()
    }
} finally {
    $speech.Dispose()
}
