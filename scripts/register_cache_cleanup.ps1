[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [string]$DatabasePath,
    [string]$Python = "python",
    [string]$TaskName = "YT-MCP Public Cache Cleanup"
)

$ErrorActionPreference = "Stop"
$pythonPath = (Get-Command $Python -CommandType Application).Source
$database = [IO.Path]::GetFullPath($DatabasePath)
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "../src")).Path
$account = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute $pythonPath -WorkingDirectory $source `
    -Argument ('-m yt_mcp.cache_cleanup --db "{0}"' -f $database)
$triggers = @(
    New-ScheduledTaskTrigger -Daily -At "03:00"
    New-ScheduledTaskTrigger -AtLogOn -User $account
)
$principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries

if ($PSCmdlet.ShouldProcess($TaskName, "Register daily and at-logon public cache cleanup")) {
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $triggers `
        -Principal $principal -Settings $settings -ErrorAction Stop
}
