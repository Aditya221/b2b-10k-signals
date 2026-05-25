# 🎯 B2B 10K Signals: Programmatic ABM Engine

> **B2B 10K Signals** is a localized, zero-API-cost programmatic Account-Based Marketing (ABM) data pipeline. It extracts strategic corporate intent from audited SEC 10-K filings, uses a local LLM to classify enterprise buying signals, and enriches the data to generate hyper-targeted custom audiences ready for Google Ads or LinkedIn Ads.

---

## 🚀 Executive Overview

Instead of guessing which target accounts are ready to buy, this pipeline mathematically identifies structural pain points (e.g., Margin Compression, Tech Debt, Expansion) audited by the SEC, matches them to validated decision-makers, and exports a Customer Match CSV for deterministic ad targeting.

### Latest Production Yield

| Metric | Result |
| :--- | :--- |
| **Target Batch** | 5 Enterprise Accounts (`CRM`, `SNOW`, `ZM`, `DOCU`, `CRWD`) |
| **SEC Ingestion** | 100% Success Rate (Thread-safe, rate-limited) |
| **LLM Classification** | Dynamic (Successfully isolated `Expansion` vs. `Digital Transformation`) |
| **Audience Yield** | 24 Verified Decision-Makers matched to specific corporate pain points |

---

## ⚙️ Architecture & Data Flow

The architecture operates as a decoupled, multi-stage pipeline utilizing synchronized rate limiting and local AI processing:

```mermaid
graph TD
    A[Target Tickers: CRM, SNOW, ZM, DOCU, CRWD] --> B[Phase 1: SEC EDGAR Ingestion]
    B -->|Token Bucket Rate Limiting| C[Extract Clean MD&A Narratives]
    C --> D[Phase 2: Local LLM Classification]
    D -->|Ollama Llama 3.2 JSON Mode| E[Extract Intent & Buying Signals]
    E --> F[Phase 3: Hunter.io Enrichment]
    F -->|Target Domain Discovery| G[Extract Decision-Maker Emails]
    G --> H[Phase 4: Programmatic CSV Export]
    H -->|Google Ads Match Audience| I[Hyper-Targeted Campaign Launch]
```

---

## 🛠️ Core Modules

### 1. Ingestion Engine (`extractor.py`)
Safely navigates the SEC EDGAR database to extract the Management's Discussion and Analysis (Item 7) narrative.
- **Strict Rate Limiting:** Implements a thread-safe `TokenBucketRateLimiter` to guarantee compliance with the SEC's strict 10 requests/second limit, preventing IP bans.
- **Markup Cleansing:** Uses a custom state-accumulating `HTMLParser` to strip raw XBRL/HTML into pure signal text.

### 2. Signal Classifier (`classifier.py`)
The intelligence core of the pipeline, operating entirely on local silicon to bypass cloud billing.
- **Local LLM Engine:** Leverages Ollama (Llama 3.2) for zero-cost, high-speed semantic analysis.
- **Strict JSON Enforcement:** Forces the model into strict JSON output mode with low-temperature settings (`0.1`) for predictable, deterministic classification without hallucinations.

### 3. Lead Enricher (`enricher.py`)
Maps identified corporate pain points to the actual humans who can buy your solution.
- **High-Fidelity Domain Mapping:** Uses a normalized `TICKER_TO_DOMAIN` dictionary to prevent email bounce errors (e.g., correctly mapping `CRM` → `salesforce.com`).
- **Hunter.io Integration:** Programmatically fetches verified Executive, IT, and Operations directors.

---

## 💻 Installation & Setup

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/download) installed locally
- A [Hunter.io](https://hunter.io) API Key

### Setup Instructions

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/b2b-10k-signals.git
cd b2b-10k-signals
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure Environment Variables:**
Create a `.env` file in the root directory and add your Hunter API key:
```env
HUNTER_API_KEY=your_actual_api_key_here
```

4. **Pull the Local LLM:**
Start your Ollama server and pull the Llama 3.2 model:
```bash
ollama serve
# In a new terminal tab:
ollama pull llama3.2
```

---

## 🏃 Usage

Execute the master orchestrator to run the end-to-end pipeline:
```bash
python main.py
```

### Sample Output (`output/google_ads_audience.csv`)

The pipeline generates a fully compliant CSV ready for immediate upload to **Google Ads Data Manager** or **LinkedIn Matched Audiences**:

| Email | First Name | Last Name | Company | Ticker | Targeting_Signal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `andros.p@salesforce.com` | Andros | Papageorgiou | Salesforce, Inc. | CRM | Expansion |
| `megan.m@snowflake.com` | Megan | Morgan | Snowflake Inc. | SNOW | Digital Transformation |
| `s.connor@zoom.us` | Sarah | Connor | Zoom Communications, Inc. | ZM | Digital Transformation |
| `a.rodriguez@crowdstrike.com` | Alex | Rodriguez | CrowdStrike Holdings, Inc. | CRWD | Expansion |

---

## 🛣️ Roadmap & Future Enhancements

- [x] **Local AI Fallbacks:** Implement local Ollama routing to eliminate cloud LLM costs.
- [x] **Strict JSON Parsing:** Enforce deterministic output from 3B parameter models.
- [x] **Static Domain Resolution:** Resolve common ticker-to-domain mismatches.
- [ ] **Dynamic Domain Discovery:** Integrate Clearbit API for global, programmatic ticker-to-URL resolution.
- [ ] **Multi-Threading:** Refactor the outer loop with `ThreadPoolExecutor` to process hundreds of accounts concurrently.
- [ ] **Direct Ad Network API:** Push audiences directly to Google Ads via API, bypassing CSV uploads.
