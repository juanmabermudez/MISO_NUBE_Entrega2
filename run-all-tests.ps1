# Quick test script - runs all test suites and captures summary

$apps = @("offers", "routes", "posts", "users")
$results = @()

foreach ($app in $apps) {
    Write-Host "Running $app tests..." -ForegroundColor Yellow
    $collection = ".evaluator/entrega1_$($app).json"
    
    try {
        # Run newman and capture JSON output
        $output = & newman run $collection --environment .evaluator/env-k8s.json --reporter json --suppress-warnings *>&1
        $lastJsonLine = $output | Select-Object -Last 1
        
        # Try to parse as JSON
        if ($lastJsonLine -match '^\{') {
            $json = $lastJsonLine | ConvertFrom-Json
            $stats = $json.run.stats
            $failures = $json.run.failures.Count
            
            $result = @{
                app = $app
                requests = $stats.requests.total
                assertions = $stats.assertions.total
                failures = $failures
                status = if ($failures -eq 0) { "✅ PASS" } else { "❌ FAIL" }
            }
            $results += $result
        }
    } catch {
        Write-Host "Error testing $app`: $_" -ForegroundColor Red
    }
}

Write-Host "`n========== TEST SUMMARY ==========" -ForegroundColor Cyan
$results | ForEach-Object {
    Write-Host "$($_.status) - $($_.app): $($_.requests) requests, $($_.assertions) assertions, $($_.failures) failures"
}
