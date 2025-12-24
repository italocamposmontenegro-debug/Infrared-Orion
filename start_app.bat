@echo off
echo Starting Infrared Orion System...

start cmd /k "cd app/backend && uvicorn main:app --reload --port 8000"
echo Backend started on port 8000...

start cmd /k "cd app/frontend && npm run dev"
echo Frontend started on port 3000...

echo System Online. Access at http://localhost:3000
pause
