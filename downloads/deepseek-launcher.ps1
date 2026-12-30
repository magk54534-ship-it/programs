# DeepSeek-V4.1-Flash-1017-Distill-Qwen-9B Q4_K_M + OpenCode launcher
$model = "C:\Users\Master\models\DeepSeek-V4.1-Flash-1017-Distill-Qwen-9B-Q4_K_M.gguf"
$llama = Get-ChildItem "C:\Users\Master\llama.cpp*\llama-server.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $llama) { $llama = Get-Command llama-server -ErrorAction SilentlyContinue }
if (-not $llama) { Write-Host "llama-server not found"; exit 1 }
$exe = if ($llama.FullName) { $llama.FullName } else { $llama.Source }
$env:CUDA_MODULE_LOADING = "EAGER"
$args = @("-m",$model,"--host","127.0.0.1","--port","18086","-ngl","99","-c","16384","--alias","deepseek-flash-9b","-fa","on","--cache-type-k","q8_0","--cache-type-v","q8_0","-b","512","-ub","512","--jinja")
$server = Start-Process $exe -ArgumentList $args -WindowStyle Hidden -PassThru
try {
  for ($i=0; $i -lt 120; $i++) {
    try { Invoke-RestMethod "http://127.0.0.1:18086/health" -TimeoutSec 2 | Out-Null; break } catch { Start-Sleep 1 }
  }
  $oc = Start-Process "opencode" -PassThru
  $oc.WaitForExit()
} finally {
  if ($server -and -not $server.HasExited) { Stop-Process -Id $server.Id -Force }
}
