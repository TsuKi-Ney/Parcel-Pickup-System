Set-Location "$PSScriptRoot\..\backend"
if (-not (Test-Path ".venv-local\Scripts\python.exe")) {
  python -m venv .venv-local
}
.\.venv-local\Scripts\python.exe -m pip install -r requirements.txt
.\.venv-local\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload

