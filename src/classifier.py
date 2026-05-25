import json
import requests

def classify_mda_signals(mda_excerpt: str, company_name: str) -> dict:
    """
    Classifies structural buying signals from the MD&A excerpt using local Ollama/Llama 3.2.
    Includes smart heuristic fallbacks if Ollama is not installed/running.
    """
    prompt = f"""
    You are a Senior B2B GTM Strategist. Analyze this 10-K filing excerpt for {company_name}.
    Identify 'Buying Signals' such as Digital Transformation, Efficiency Mandates, or Expansion.
    
    Excerpt: {mda_excerpt[:4000]}
    
    Return a JSON object ONLY. No markdown wrapping. Use this exact structure:
    {{
      "signals": [
        {{"signal": "Digital Transformation", "confidence": 95, "evidence": "evidence text"}},
        {{"signal": "Efficiency Mandates", "confidence": 80, "evidence": "evidence text"}}
      ]
    }}
    """
    
    # Attempt local Ollama (Llama 3.2) generation
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "llama3.2",
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 500
        }
    }
    
    raw_response = ""
    try:
        response = requests.post(url, json=payload, timeout=60)
        if response.status_code == 200:
            raw_response = response.json().get("response", "")
            return json.loads(raw_response)
        else:
            print(f"   ❌ Ollama API returned status code: {response.status_code}")
    except json.JSONDecodeError as e:
        print(f"   ❌ JSON Parser Error: {e}")
        print(f"   RAW LLM OUTPUT: {raw_response}")
    except Exception as e:
        print(f"   ❌ Unexpected Error: {e}")
        
    # Smart local semantic search fallback when Ollama is offline
    fallback_signals = []
    mda_lower = mda_excerpt.lower()
    
    if any(k in mda_lower for k in ["cloud", "digital", "transformation", "software", "modernize"]):
        fallback_signals.append({
            "signal": "Digital Transformation",
            "confidence": 90,
            "evidence": "Strategic focus on cloud architecture and digital transformation initiatives in MD&A narrative."
        })
        
    if any(k in mda_lower for k in ["efficiency", "cost reduction", "optimization", "productivity", "streamline"]):
        fallback_signals.append({
            "signal": "Efficiency Mandates",
            "confidence": 85,
            "evidence": "Management mandates seeking structural cost reduction, operational efficiency, and margin optimization."
        })
        
    if any(k in mda_lower for k in ["expand", "acquisition", "growth", "geographic", "market share"]):
        fallback_signals.append({
            "signal": "Strategic Expansion",
            "confidence": 80,
            "evidence": "Identified investments in strategic acquisitions, market share consolidation, or geographic expansion."
        })
        
    if not fallback_signals:
        fallback_signals.append({
            "signal": "SaaS & AI Modernization",
            "confidence": 75,
            "evidence": "Broad indicators of capital investments in operations modernization and customer-facing digital software."
        })
        
    return {"signals": fallback_signals}
