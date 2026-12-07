\<div align="center">

# 🧾 INVOICE INTELLIGENCE

### From Raw Invoices to Explainable Decisions.

**An intelligent invoice processing and validation system that transforms unstructured invoice documents into structured data, business checks, and transparent financial decisions.**

\<br>

\<a href="[https://github.com/Sudhakar-2005/invoice-intelligence](https://github.com/Sudhakar-2005/invoice-intelligence)"> \<img src="[https://img.shields.io/badge/PROJECT-OPEN%20SOURCE-111827?style=for-the-badge&logo=github](https://img.shields.io/badge/PROJECT-OPEN%20SOURCE-111827?style=for-the-badge\&logo=github)" alt="Open Source"> \</a> \<img src="[https://img.shields.io/badge/AI-Document%20Intelligence-7C3AED?style=for-the-badge](https://img.shields.io/badge/AI-Document%20Intelligence-7C3AED?style=for-the-badge)" alt="Document Intelligence"> \<img src="[https://img.shields.io/badge/WORKFLOW-Explainable%20Decisions-0D9488?style=for-the-badge](https://img.shields.io/badge/WORKFLOW-Explainable%20Decisions-0D9488?style=for-the-badge)" alt="Explainable Decisions">

\<br>\<br>

**Upload. Extract. Validate. Decide.**

*A practical exploration of intelligent financial workflow automation.*

\</div>

---

## 🎯 The Problem

Invoice processing looks simple — until real-world complexity shows up.

Businesses deal with invoices containing inconsistent formats, duplicate submissions, mismatched purchase orders, incorrect totals, and values outside expected tolerances.

Manual verification is time-consuming. Blind automation is risky.

### The idea

Invoice Intelligence brings these checks into one transparent workflow.

Instead of simply extracting invoice data and trusting the result, the system validates the extracted information against business rules and produces an explainable outcome.

> **The goal isn't just to automate invoice processing. It's to make every processing decision understandable.**

---

## ⚙️ How It Works

```mermaid
flowchart TD
    A["📄 Upload Invoice PDF"] --> B["🔍 Extract Invoice Data"]
    B --> C["🧹 Normalize & Validate"]
    C --> D["🏢 Vendor Verification"]
    D --> E["🔁 Duplicate Detection"]
    E --> F["📦 Purchase Order Matching"]
    F --> G["📏 Tolerance & Business Rule Checks"]
    G --> H{"Decision Engine"}
    H -->|All Checks Pass| I["🟢 APPROVE"]
    H -->|Duplicate or Invalid| J["🔴 REJECT"]
    H -->|Uncertain or Mismatch| K["🟡 MANUAL REVIEW"]
    I --> L["📊 Dashboard & Run History"]
    J --> L
    K --> L
```

### Processing pipeline

| Stage               | Responsibility                                    |
| ------------------- | ------------------------------------------------- |
| Document Ingestion  | Accept invoice PDF files                          |
| Data Extraction     | Extract relevant invoice fields                   |
| Validation          | Check required fields and data consistency        |
| Vendor Verification | Validate vendor-related information               |
| Duplicate Detection | Identify duplicate invoice submissions            |
| PO Matching         | Compare invoice information with purchase orders  |
| Tolerance Checks    | Detect financial mismatches beyond allowed limits |
| Decision Engine     | Generate a deterministic business outcome         |
| Audit & History     | Preserve processing results and explanations      |

---

## 🧠 Explainable Decision Engine

The system uses three outcomes.

\<table>
\<thead>
\<tr>
\<th>Decision\</th>
\<th>Meaning\</th>
\<th>Action\</th>
\</tr>
\</thead>
\<tbody>
\<tr>
\<td>🟢 \<b>APPROVE\</b>\</td>
\<td>All required validations pass.\</td>
\<td>Invoice passes the configured automated checks.\</td>
\</tr>
\<tr>
\<td>🔴 \<b>REJECT\</b>\</td>
\<td>A disqualifying condition is detected.\</td>
\<td>Invoice is rejected with a recorded reason.\</td>
\</tr>
\<tr>
\<td>🟡 \<b>MANUAL REVIEW\</b>\</td>
\<td>A mismatch or uncertain condition requires human judgment.\</td>
\<td>Invoice is flagged instead of being blindly approved.\</td>
\</tr>
\</tbody>
\</table>

### Why this matters

- Decisions are based on explicit validation rules.
- Failed checks can be explained.
- Uncertain cases are not silently approved.
- Processing results are available for review.
- Financial workflow automation remains bounded by the implemented rules.

> This project demonstrates invoice decision support. It does not initiate payments or replace human financial authorization.

---

## ✨ Features

\<table>
\<tr>
\<td width="50%">

### 📄 Document Processing

Upload PDF invoices and extract relevant invoice information.

\</td>
\<td width="50%">

### 🔎 Validation Pipeline

Check required data, consistency, vendors, duplicates, and purchase orders.

\</td>
\</tr>
\<tr>
\<td width="50%">

### 🧠 Explainable Decisions

Understand why an invoice was approved, rejected, or flagged.

\</td>
\<td width="50%">

### 📊 Interactive Dashboard

View processing outcomes and invoice workflow information.

\</td>
\</tr>
\<tr>
\<td width="50%">

### 🕘 Run History

Review previously processed invoices and their recorded results.

\</td>
\<td width="50%">

### ⚡ Event-Based Progress

Display processing stages and workflow events in the frontend.

\</td>
\</tr>
\</table>

---

## 🖥️ Application Preview

\<div align="center">

### Dashboard

\<img src="docs/screenshots/dashboard.png" width="100%" alt="Invoice Intelligence Dashboard">

\<sub>Replace this image path with your actual dashboard screenshot.\</sub>

\<br>\<br>

### Invoice Processing

\<img src="docs/screenshots/invoice-processing.png" width="100%" alt="Invoice Processing Interface">

\<sub>Invoice upload, processing stages, and decision information.\</sub>

\<br>\<br>

### Decision Explanation

\<img src="docs/screenshots/decision-result.png" width="100%" alt="Invoice Decision Result">

\<sub>Example of a processing outcome and its validation explanation.\</sub>

\</div>

---

## 🛠️ Technology Stack

\<table>
\<thead>
\<tr>
\<th>Layer\</th>
\<th>Technology\</th>
\<th>Purpose\</th>
\</tr>
\</thead>
\<tbody>
\<tr>
\<td>Frontend\</td>
\<td>React, TypeScript, Vite\</td>
\<td>Interactive user interface\</td>
\</tr>
\<tr>
\<td>Styling\</td>
\<td>Tailwind CSS\</td>
\<td>Responsive UI design\</td>
\</tr>
\<tr>
\<td>Backend\</td>
\<td>Python, FastAPI\</td>
\<td>API and processing workflow\</td>
\</tr>
\<tr>
\<td>Validation\</td>
\<td>Pydantic\</td>
\<td>Structured data validation\</td>
\</tr>
\<tr>
\<td>Persistence\</td>
\<td>SQLAlchemy, SQLite\</td>
\<td>Database access and storage\</td>
\</tr>
\<tr>
\<td>PDF Processing\</td>
\<td>PyMuPDF\</td>
\<td>PDF text extraction\</td>
\</tr>
\<tr>
\<td>OCR Fallback\</td>
\<td>Tesseract\</td>
\<td>Scanned document text recognition\</td>
\</tr>
\</tbody>
\</table>

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js and npm
- Git
- Tesseract OCR — required for the OCR fallback workflow

### 1. Clone the repository

```bash
git clone https://github.com/Sudhakar-2005/invoice-intelligence.git
cd invoice-intelligence
```

### 2. Set up the backend

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows CMD:**

```cmd
.venv\Scripts\activate.bat
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

> Update the Uvicorn module path if the backend entry point differs in your checkout.

### 3. Set up the frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

### 4. Open the application

| Service           | Address                                                  |
| ----------------- | -------------------------------------------------------- |
| Frontend          | [http://localhost:5173](http://localhost:5173)           |
| Backend           | [http://127.0.0.1:8000](http://127.0.0.1:8000)           |
| API Documentation | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |

---

## 🧪 Testing & Verification

The project was evaluated against a defined set of invoice processing scenarios.

| Verification                | Result             |
| --------------------------- | ------------------ |
| Backend automated tests     | 18 tests passed    |
| Acceptance scenarios        | 7 scenarios passed |
| Invoice approval workflow   | Verified           |
| Duplicate invoice rejection | Verified           |
| Financial tolerance review  | Verified           |
| Frontend build              | Successful         |
| Browser workflow checks     | Completed          |

### Acceptance scenarios

| Scenario                               | Expected Outcome                           |
| -------------------------------------- | ------------------------------------------ |
| Valid invoice                          | APPROVE                                    |
| Duplicate invoice                      | REJECT                                     |
| Invoice exceeding configured tolerance | MANUAL REVIEW                              |
| Additional validation cases            | Outcome based on configured business rules |

\<details>
\<summary>\<b>View verification details\</b>\</summary>

\<br>

The test suite and acceptance checks cover the configured invoice processing workflow, validation rules, and decision outcomes.

These results demonstrate the implemented scenarios. They should not be interpreted as proof of production readiness, universal invoice compatibility, or complete OCR reliability.

\</details>

---

## ⚠️ Known Limitations

Engineering is about being honest with what works — and what still needs work.

| Area                 | Limitation                                                                                                 |
| -------------------- | ---------------------------------------------------------------------------------------------------------- |
| Scanned PDFs         | OCR fallback has not been fully verified in an environment with Tesseract installed                        |
| Live Progress        | SSE currently replays stored workflow events rather than providing fully verified concurrent live progress |
| Document Variability | Unusual invoice layouts may require additional extraction and validation rules                             |
| Decision Scope       | Outcomes depend on the configured business rules and available invoice data                                |
| Production Readiness | This project is a workflow automation prototype, not a production financial authorization platform         |

### What's next?

- Improve OCR coverage for scanned invoices.
- Strengthen extraction for diverse invoice layouts.
- Expand validation and acceptance scenarios.
- Improve real-time processing event delivery.
- Add more comprehensive audit and operational monitoring.

---

## 👨‍💻 About the Project

\<div align="center">

### Built by Sudhakar

**Computer Science & Business Systems | AI Engineering Enthusiast**

A hands-on project exploring how document processing, backend engineering, structured validation, and explainable decision systems can come together to solve a practical business problem.

\<br>

\<a href="[https://github.com/Sudhakar-2005](https://github.com/Sudhakar-2005)">
\<img src="[https://img.shields.io/badge/GitHub-Sudhakar--2005-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-Sudhakar--2005-181717?style=for-the-badge\&logo=github)" alt="GitHub Profile">
\</a>

\<br>\<br>

*Built to explore intelligent automation — with transparency at every step.*

\</div>

---

\<div align="center">

**INVOICE INTELLIGENCE**

*Less manual checking. More explainable decisions.*

\</div>
