cd D:\Projects\security-research-lab
[System.IO.File]::WriteAllText("$PWD\README.md", (Get-Clipboard -Raw), (New-Object System.Text.UTF8Encoding($false)))
git add README.md
git commit -m "docs: add main research catalog README"
git push