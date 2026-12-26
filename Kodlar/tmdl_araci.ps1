# ALTAVERA PULSE - TMDL klasorunu Power BI Desktop kurulumundaki Tabular kitapligiyla yukler ve dogrular.
# Kullanim: powershell -File Kodlar\tmdl_araci.ps1 -Kaynak <definition klasoru> [-Hedef <klasor>]
# -Hedef verilirse model, Power BI'in kendi bicimiyle bu klasore yeniden yazilir.
# Hazırlayan: Sadullah Berke Türkmen
param([Parameter(Mandatory)][string]$Kaynak, [string]$Hedef)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$bin = 'C:\Program Files\Microsoft Power BI Desktop\bin'
# Kitaplik eski surumlerde Microsoft.AnalysisServices.*, yenilerde Microsoft.PowerBI.* adiyla gelir
$on = if (Test-Path "$bin\Microsoft.PowerBI.Tabular.dll") { 'Microsoft.PowerBI' } else { 'Microsoft.AnalysisServices' }
foreach ($d in "$on.Amo.Core", "$on.Core", "$on.Amo", $on, "$on.Tabular.Json", "$on.Tabular") {
    if (Test-Path "$bin\$d.dll") { [void][Reflection.Assembly]::LoadFrom("$bin\$d.dll") }
}
try {
    $db = [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder($Kaynak)
    $m = $db.Model
    $v = $m.Validate()
    if ($v.ContainsErrors) { $v.Errors | ForEach-Object { "HATA: $($_.Message)" }; exit 1 }
    if ($Hedef) { [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::SerializeDatabaseToFolder($db, $Hedef) }
    $olcu = 0; $sutun = 0
    foreach ($t in $m.Tables) { $olcu += $t.Measures.Count; $sutun += @($t.Columns | Where-Object { $_.Type -ne 'RowNumber' }).Count }
    "TAMAM tablo=$($m.Tables.Count) sutun=$sutun iliski=$($m.Relationships.Count) olcu=$olcu uyumluluk=$($db.CompatibilityLevel)"
} catch {
    $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
    "HATA: $($e.GetType().Name): $($e.Message)"
    foreach ($p in 'Document', 'Line', 'LineText') { if ($e.PSObject.Properties[$p]) { "  ${p}: $($e.$p)" } }
    exit 1
}
