# Run the kannada.life backend on THIS device (same-device hosting).
# Keep this window open. The public frontend lives on GitHub Pages and calls
# this backend only for subscriptions / Studio / API / analytics.
# For public internet access to the backend, expose it via a tunnel:
#   cloudflared tunnel --url http://localhost:8000   (route api.kannada.life -> localhost:8000)
# or: ngrok http 8000
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\..")
.\.venv\Scripts\python.exe manage.py migrate --noinput
.\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
