# SmartCare Adhere-ET OCR & adhere2Regimen

Offline-first React Native (Expo) mobile OCR module + Python (`FastAPI` / `adhere2Regimen`) adherence backend engineered by **EASE AFRICA** (`easeafrica.org.et`).

## Monorepo Structure
- **Root (`/`)**: Expo SDK 52 Android app (`TB-adhere-ocr`) with on-device `@react-native-ml-kit/text-recognition`, volatile-memory photo purge, LTFU risk scoring, and offline SQLite sync queue (`POST /api/v1/sync/enrollments`).
- **`backend/`**: `adhere2Regimen` FastAPI sync server, SQLite/SQL relational schema (`patients`, `regimens`, `reminder_logs`, `adherence_confirmations`), risk-stratified `AdherenceScheduler`, and `DryRunMockSMSDispatcher`.

## Running the Backend (`backend/`)
```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

Run backend tests & dry-run simulation:
```bash
cd backend
pytest -v
python main.py
```

## Running / Building the Mobile App
Set `EXPO_PUBLIC_API_URL` (e.g., `http://<your-server-ip>:8000` or `https://api.easeafrica.org.et`) and `EXPO_PUBLIC_FACILITY_CODE` in `.env` (see `.env.example`), then build natively:
```bash
npm install
npx expo prebuild --platform android
npx expo run:android
```
