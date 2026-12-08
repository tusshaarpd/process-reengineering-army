# Copy the agents and /reengineer into a project folder (default: current) or your user config (-User),
# and the shared kit (references, deck builder, example) into ~/.claude/bpr-army.
param([string]$Project = ".", [switch]$User)
$here = Split-Path -Parent $PSScriptRoot
if ($User) { $dest = Join-Path $HOME ".claude" } else { $dest = Join-Path $Project ".claude" }
New-Item -ItemType Directory -Force (Join-Path $dest "agents"), (Join-Path $dest "commands") | Out-Null
Copy-Item (Join-Path $here "agents\*.md") (Join-Path $dest "agents")
Copy-Item (Join-Path $here "commands\*.md") (Join-Path $dest "commands")
$kit = Join-Path $HOME ".claude\bpr-army"
New-Item -ItemType Directory -Force (Join-Path $kit "reference"), (Join-Path $kit "examples") | Out-Null
Copy-Item (Join-Path $here "reference\*.md") (Join-Path $kit "reference")
Copy-Item (Join-Path $here "scripts\build_deck.py") $kit
Copy-Item (Join-Path $here "examples\sample-deck.json") (Join-Path $kit "examples")
python -m pip install -q python-pptx
Write-Host "Installed 6 agents and /reengineer into $dest; kit in $kit"
