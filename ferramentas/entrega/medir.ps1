# Mede copias do jogo com outro nome de projeto (testes/medidor.gd como autoload). Nunca toca no jogo nem nos dados do Quinas.
# -Raiz tem uma pasta por copia, com MareBrava.exe; -Nome e o nome do projeto delas: a pasta de dados guarda-se e comeca vazia em cada uma.
param([string]$Raiz, [string[]]$Quais, [string]$Nome = "MB Medidas novo")
$dados = Join-Path $env:APPDATA "Godot\app_userdata\$Nome"
if ($Nome -notlike "MB Medidas*") { throw "So para copias de medir" }
foreach ($q in $Quais) {
  $exe = Join-Path $Raiz "$q\MareBrava.exe"
  $csv = Join-Path $Raiz "memoria-$q.csv"
  if (Test-Path $dados) { Rename-Item $dados ("$Nome " + (Get-Date -Format "HHmmss")) }
  "unix;pid;gestor_mb;reservada_mb;responde" | Out-File $csv -Encoding utf8
  foreach ($vez in 1,2) {
    Start-Process $exe -ArgumentList "--audio-driver","Dummy","--","--prova"
    $inicio = Get-Date; $parado = 0
    while ($parado -lt 6 -and ((Get-Date) - $inicio).TotalSeconds -lt 450) {
      Start-Sleep -Milliseconds 700
      $ps = Get-Process | Where-Object { $_.Path -eq $exe }
      if (-not $ps) { $parado++; continue }
      $parado = 0
      foreach ($p in $ps) {
        $w = Get-CimInstance Win32_PerfRawData_PerfProc_Process -Filter "IDProcess=$($p.Id)" -ErrorAction SilentlyContinue
        $u = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() / 1000
        "$u;$($p.Id);$([int]($w.WorkingSetPrivate/1MB));$([int]($p.PrivateMemorySize64/1MB));$($p.Responding)" | Out-File $csv -Append -Encoding utf8
      }
    }
    Get-Process | Where-Object { $_.Path -eq $exe } | Stop-Process
    "--- fim da abertura $vez" | Out-File $csv -Append -Encoding utf8
  }
  Copy-Item (Join-Path $dados "medidas.txt") (Join-Path $Raiz "medidas-$q.txt")
  New-Item -ItemType Directory -Force (Join-Path $Raiz "imagens-$q") | Out-Null
  Copy-Item (Join-Path $dados "*.png") (Join-Path $Raiz "imagens-$q")
  Compress-Archive (Join-Path $dados "shader_cache\*") (Join-Path $Raiz "efeitos-$q.zip") -Force
}
"acabou" | Out-File (Join-Path $Raiz "acabou.txt")
