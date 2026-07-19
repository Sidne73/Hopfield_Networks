param(
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$InvestigationRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

function Invoke-InDirectory {
    param(
        [Parameter(Mandatory = $true)][string]$Directory,
        [Parameter(Mandatory = $true)][string[]]$Arguments
    )

    Push-Location -LiteralPath $Directory
    try {
        & $PythonExe @Arguments
        if ($LASTEXITCODE -ne 0) {
            throw "Python command failed in $Directory with exit code $LASTEXITCODE"
        }
    }
    finally {
        Pop-Location
    }
}

$ExperimentRoot = Join-Path $InvestigationRoot "experiments"

Invoke-InDirectory `
    (Join-Path $ExperimentRoot "control_compatibility") `
    @("run_experiment.py")
Invoke-InDirectory `
    (Join-Path $ExperimentRoot "control_compatibility") `
    @("run_resolution_sweep.py")
Invoke-InDirectory `
    (Join-Path $ExperimentRoot "multi_memory_quantum") `
    @("run_experiments.py")
Invoke-InDirectory `
    (Join-Path $ExperimentRoot "classical_quantum_comparison") `
    @("run_experiment.py")
Invoke-InDirectory `
    (Join-Path $ExperimentRoot "reviewer_primary_diagnostics") `
    @("run_diagnostics.py")
Invoke-InDirectory `
    (Join-Path $ExperimentRoot "generator_and_robustness_audit") `
    @("run_audit.py")
Invoke-InDirectory `
    (Join-Path $ExperimentRoot "classical_scope_audit") `
    @("run_audit.py")
Invoke-InDirectory `
    (Join-Path $InvestigationRoot "peer_review_revision\theory_corrections") `
    @("verify_two_memory_theorem.py")

$OptionalRuns = @(
    @((Join-Path $InvestigationRoot "theory"), "task_hierarchy.py"),
    @((Join-Path $InvestigationRoot "theory"), "capacity_protection_bound.py"),
    @((Join-Path $ExperimentRoot "optimal_system_recovery"), "run_experiment.py"),
    @((Join-Path $ExperimentRoot "multi_memory_quantum"), "run_control_ablation.py"),
    @((Join-Path $InvestigationRoot "experimental_feasibility"), "break_even_model.py")
)

foreach ($Entry in $OptionalRuns) {
    $Directory = $Entry[0]
    $Script = $Entry[1]
    if (Test-Path -LiteralPath (Join-Path $Directory $Script)) {
        Invoke-InDirectory $Directory @($Script)
    }
}

$TestDirectories = @(
    (Join-Path $ExperimentRoot "control_compatibility"),
    (Join-Path $ExperimentRoot "multi_memory_quantum"),
    (Join-Path $ExperimentRoot "classical_quantum_comparison"),
    (Join-Path $ExperimentRoot "optimal_system_recovery"),
    (Join-Path $ExperimentRoot "reviewer_primary_diagnostics"),
    (Join-Path $ExperimentRoot "generator_and_robustness_audit"),
    (Join-Path $ExperimentRoot "classical_scope_audit"),
    (Join-Path $InvestigationRoot "peer_review_revision\theory_corrections")
)

foreach ($Directory in $TestDirectories) {
    if (Test-Path -LiteralPath $Directory) {
        Invoke-InDirectory $Directory @("-m", "pytest", "-q")
    }
}

Invoke-InDirectory (Join-Path $InvestigationRoot "paper") @("validate_source.py")

Write-Output "All available experiments and tests completed successfully."
