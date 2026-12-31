$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$repo="pandalordOTL/agent_test"
$url="https://github.com/$repo.git"
$remote=git ls-remote $url
if ($LASTEXITCODE -ne 0 -or $remote) { throw "Check access or existing branches before publishing." }
$temp=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
$project=New-Item -ItemType Directory -Path (Join-Path $temp.FullName (Split-Path $PSScriptRoot -Leaf))
Copy-Item -Path *.py,*.md,results.csv,*.pptx,*.docx,*.ps1,requirements.txt,algorithms,docs -Exclude creditcard.csv -Destination $project.FullName -Recurse
Copy-Item docs $temp.FullName -Recurse
Set-Location $temp.FullName
git init -b main
if ($LASTEXITCODE) {throw "git init failed"}
git add .
if ($LASTEXITCODE) {throw "git add failed"}
git commit -m "Publish A120E114 credit card experiment"
if ($LASTEXITCODE) {throw "git commit failed"}
git push $url main
if ($LASTEXITCODE) {throw "git push failed"}
gh api --method POST "repos/$repo/pages" -f "source[branch]=main" -f "source[path]=/docs"
if ($LASTEXITCODE) {throw "Configure Pages in repository settings."}

