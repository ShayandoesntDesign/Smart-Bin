# Local frontend development

The frontend lives in `frontend/` and runs independently from the local FastAPI
applications. Before installing packages or browsers on this Windows machine, keep
large caches on `E:` because free space on `C:` is limited.

```powershell
npm config set cache "E:\Smart Bin\.cache\npm"
[Environment]::SetEnvironmentVariable('PLAYWRIGHT_BROWSERS_PATH', 'E:\Smart Bin\.cache\ms-playwright', 'User')
$env:PLAYWRIGHT_BROWSERS_PATH = 'E:\Smart Bin\.cache\ms-playwright'
cd 'E:\Smart Bin\frontend'
npm install
npx playwright install chromium
npm run dev -- --host 127.0.0.1
```

The Playwright configuration uses Vite's development port `5173`. Set
`VITE_API_BASE_URL` only to a verified local backend URL; no production URL is
provided by this project. The FastAPI/SQLite/serverless compatibility finding
remains an open production blocker.

Verification evidence from the Phase B closeout: local simulation API health and
status returned HTTP 200; invalid `limit=0` returned HTTP 422; the protected
platform endpoint without a bearer token returned HTTP 401. These are local
requests only and do not establish Vercel persistence or production availability.
