\# SignalSentry – AI-Powered API Reliability Platform



SignalSentry is an API monitoring and reliability platform designed to monitor API availability, measure response times, detect performance anomalies, and track incidents through a centralized dashboard.



\## Features



\- \*\*API Monitoring:\*\* Monitor multiple APIs and check their availability.

\- \*\*Health Checks:\*\* View API status and HTTP response codes.

\- \*\*Performance Analytics:\*\* Track response times, averages, minimums and maximums.

\- \*\*Anomaly Detection:\*\* Identify unusual response-time behaviour using statistical analysis.

\- \*\*Anomaly Severity:\*\* Classify detected anomalies by severity.

\- \*\*Incident Management:\*\* Track incidents and their resolution status.

\- \*\*Monitoring History:\*\* Review previous monitoring records.

\- \*\*History Filters:\*\* Filter records by all, online, offline and anomalies.

\- \*\*Dashboard:\*\* View monitoring information in one place.



\## Technology Stack



\### Frontend

\- React

\- JavaScript

\- Vite

\- CSS



\### Backend

\- Python

\- FastAPI

\- Uvicorn

\- SQLAlchemy

\- HTTPX

\- NumPy



\### Database

\- SQLite



\## Project Structure



```text

SignalSentry/

│

├── backend/

│   ├── app/

│   │   ├── main.py

│   │   ├── database.py

│   │   ├── models.py

│   │   └── services/

│   │       └── api\_monitor.py

│   ├── requirements.txt

│   └── other monitoring and utility modules

│

├── frontend/

│   ├── src/

│   │   ├── App.jsx

│   │   └── App.css

│   ├── package.json

│   └── index.html

│

├── .gitignore

└── README.md

```



\## Installation and Setup



\### Prerequisites



\- Python 3.10 or later

\- Node.js and npm

\- Git



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd SignalSentry

```



\### 2. Set up the backend



Create and activate a virtual environment:



```bash

python -m venv venv

```



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

cd backend

pip install -r requirements.txt

```



Start the backend:



```bash

uvicorn app.main:app --reload

```



Backend API:



`http://127.0.0.1:8000`



Interactive API documentation:



`http://127.0.0.1:8000/docs`



\### 3. Set up the frontend



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Open the frontend in your browser:



`http://localhost:5173`



\## Database



SignalSentry uses SQLite with SQLAlchemy for database operations. Database tables are created automatically when the backend starts.



The database file is generated locally and is not included in the Git repository.



\## API Health Check



The backend provides a health endpoint:



```http

GET /health

```



Example response:



```json

{

&#x20; "status": "healthy",

&#x20; "application": "SignalSentry"

}

```



\## Future Improvements



\- Public cloud deployment

\- Configurable monitoring intervals

\- Production alert notifications

\- Enhanced monitoring and analytics

\- Improved deployment configuration



\## Project Status



Core development and local functionality checks are completed. GitHub publication and public deployment are separate milestones.



\## Author



Developed as an AI and software engineering portfolio project.



\*\*SignalSentry – Monitor. Detect. Resolve.\*\*

