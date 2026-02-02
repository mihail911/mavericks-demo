# Personal Finance Categorizer

A web application that analyzes your financial transactions, auto-categorizes spending, detects subscriptions, flags anomalies, and generates monthly summaries.

## Features

- **CSV Upload**: Drag-and-drop CSV file upload
- **Auto-Categorization**: Automatically categorizes transactions into Groceries, Dining, Transportation, Entertainment, Utilities, Shopping, Healthcare, Subscriptions, Income, or Other
- **Subscription Detection**: Identifies recurring charges and calculates monthly/annual costs
- **Anomaly Detection**: Flags unusually large transactions or high spending days
- **Monthly Summary**: Shows income vs expenses, spending breakdown by category, and top merchants

## Project Structure

```
demo-app/
├── backend/           # FastAPI backend
│   ├── app.py         # Main API application
│   ├── categorizer.py # Transaction categorization logic
│   ├── anomaly_detector.py # Anomaly detection logic
│   ├── models.py      # Pydantic data models
│   └── requirements.txt
├── frontend/          # Vue 3 + Tailwind frontend
│   ├── src/
│   │   ├── App.vue
│   │   └── components/
│   └── ...
├── sample_data/       # Sample CSV for testing
│   └── sample_transactions.csv
└── README.md
```

## Setup Instructions

### Backend

1. Navigate to the backend directory:
   ```bash
   cd demo-app/backend
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the server:
   ```bash
   uvicorn app:app --reload --port 8000
   ```

The API will be available at `http://localhost:8000`

### Frontend

1. Navigate to the frontend directory:
   ```bash
   cd demo-app/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:3000`

## CSV Format

Your CSV file should have the following columns:
- `date`: Transaction date (YYYY-MM-DD format)
- `description`: Transaction description/merchant name
- `amount`: Transaction amount (positive = expense, negative = income)

Example:
```csv
date,description,amount
2024-01-15,WALMART GROCERY,85.43
2024-01-15,NETFLIX.COM,15.99
2024-01-17,SALARY DEPOSIT,-3500.00
```

## API Endpoints

- `POST /api/upload` - Upload and process CSV file
- `GET /api/transactions` - Get all transactions
- `GET /api/subscriptions` - Get detected subscriptions
- `GET /api/summary` - Get monthly summary
- `GET /api/anomalies` - Get flagged anomalies
- `GET /api/health` - Health check

## Testing

Use the sample CSV file in `sample_data/sample_transactions.csv` to test the application.
