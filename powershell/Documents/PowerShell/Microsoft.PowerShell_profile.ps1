################
# Created/Changed using: ChatGPT Sol 6.1
# HUMAN VERIFICATION: LGTM.
################
function du { dust }
function vi { nvim }
function vim { nvim }
function n { nvim }
function j { just }

. "$PSScriptRoot/yazi.ps1"

function x { exit }

if (Get-Command zoxide -ErrorAction SilentlyContinue) {
    (& zoxide init powershell --cmd cd) | Out-String | Invoke-Expression
}
if (Get-Command starship -ErrorAction SilentlyContinue) {
    (& starship init powershell) | Out-String | Invoke-Expression
}
