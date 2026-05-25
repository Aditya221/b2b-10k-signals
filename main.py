import os
import csv
import time
from dotenv import load_dotenv

# Import the core modules from the src folder
from src.extractor import extract_10k_mda
from src.classifier import classify_mda_signals
from src.enricher import fetch_decision_makers

# Load API keys
load_dotenv()
USER_AGENT = "B2B_10K_Signals contact@yourdomain.com"
# Set absolute path for the output file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(BASE_DIR, "output", "google_ads_audience.csv")
GOOGLE_ADS_HEADERS = ["Email", "First Name", "Last Name", "Company", "Ticker", "Targeting_Signal"]

# Exact domain mapping for high-fidelity Hunter.io enrichment
TICKER_TO_DOMAIN = {
    "CRM": "salesforce.com",
    "SNOW": "snowflake.com",
    "ZM": "zoom.us",
    "DOCU": "docusign.com",
    "CRWD": "crowdstrike.com"
}

def run_pipeline(tickers: list):
    print(f"🚀 Starting B2B 10K Signals Pipeline...")
    print(f"🎯 Target Accounts: {len(tickers)}\n")
    
    enriched_audience = []

    for ticker in tickers:
        print(f"{'-'*50}")
        print(f"🏢 Processing: {ticker}")
        
        # Phase 1: Extraction
        filing = extract_10k_mda(ticker, USER_AGENT)
        if not filing or not filing["mda_excerpt"]:
            print(f"   ❌ Failed to extract MD&A. Skipping.")
            continue
        
        company_name = filing["company"]
        
        # Phase 2: Classification
        print(f"   🤖 Classifying structural buying signals...")
        classification = classify_mda_signals(filing["mda_excerpt"], company_name)
        signals = classification.get("signals", [])
        
        if not signals:
            print(f"   ⚠️ No strong buying signals detected. Skipping.")
            continue
            
        primary_signal = max(signals, key=lambda x: x["confidence"])
        print(f"   ✅ Signal Locked: {primary_signal['signal']} ({primary_signal['confidence']}% confidence)")
        
        # Phase 3: Enrichment
        # Look up the exact domain, fallback to ticker.com if not found
        domain = TICKER_TO_DOMAIN.get(ticker, f"{ticker.lower()}.com")
        print(f"   🌐 Resolving domain: {domain}")
        
        contacts = fetch_decision_makers(domain)
        if not contacts:
            print(f"   ⚠️ No decision-makers found for {domain}.")
            continue
            
        # Compile Data
        for contact in contacts:
            contact["Company"] = company_name
            contact["Ticker"] = ticker
            contact["Targeting_Signal"] = primary_signal["signal"]
            enriched_audience.append(contact)
            
        time.sleep(2) # Respect API limits
        
    # Phase 4: Export
    print(f"\n{'-'*50}")
    print(f"💾 Exporting Audience to CSV...")
    
    # Defensive programming: Ensure target output directory exists
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=GOOGLE_ADS_HEADERS)
        writer.writeheader()
        for row in enriched_audience:
            writer.writerow(row)
            
    print(f"✅ SUCCESS: Pipeline Complete.")
    print(f"📊 Total Decision-Makers Extracted: {len(enriched_audience)}")
    print(f"📁 File saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    # Define your target batch of public B2B accounts
    TARGET_ACCOUNTS = ["CRM", "SNOW", "ZM", "DOCU", "CRWD"]
    
    run_pipeline(TARGET_ACCOUNTS)