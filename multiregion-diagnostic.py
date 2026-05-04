"""
==============================================================================
VERTEX AI EXHAUSTIVE ROUTING MATRIX DIAGNOSTIC (PROOF OF CONCEPT)
==============================================================================
This script programmatically tests combinations of Vertex AI endpoints, 
locations, and API versions to definitively map Google Cloud's routing behavior.

DISCLAIMER:
This script is provided strictly as a conceptual Proof of Concept (PoC) to 
illustrate the multi-region routing mechanism. It is not intended for 
production use as-is. Organizations should perform their own security, scaling, 
and compliance reviews before implementing these routing patterns in a 
production environment.

THE OBJECTIVE:
To resolve '429 RESOURCE_EXHAUSTED' errors occurring in single-region deployments 
(e.g., us-central1) by identifying the exact configuration required to route traffic 
to the High-Availability US Multi-Region pool. 

This must be achieved while strictly maintaining US data residency. The script 
iterates through permutations to empirically prove which configurations are 
accepted (200 OK) by the Google Front End (GFE) and which are rejected.
==============================================================================
"""

import sys, time
from google import genai
from google.genai.errors import APIError
from google.genai.types import HttpOptions

# ============================================================
# CONSTANT CONFIGURATION
# ============================================================
PROJECT_ID = "your-target-project-id"
MODEL_ID = "gemini-2.5-flash"
PROMPT = "Explain cloud load balancing in one sentence."

# ============================================================
# PERMUTATION VARIABLES
# ============================================================
BASE_URLS = [
    "https://us-aiplatform.googleapis.com",         # Strict US Multi-Region Subdomain
    "https://aiplatform.us.rep.googleapis.com",     # Internal US mREP 
    "https://aiplatform.googleapis.com",            # Standard Global Endpoint
    "https://us-central1-aiplatform.googleapis.com" # Standard Regional Endpoint
]

LOCATIONS = [
    "global", 
    "us", 
    "us-central1"
]

API_VERSIONS = [
    "v1", 
    "v1beta1"
]

# Terminal Aesthetics (Professional Output)
CYAN = '\033[0;36m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
NC = '\033[0m'

def run_matrix_diagnostic():
    print(f"{CYAN}=============================================================================={NC}")
    print(f"{CYAN} VERTEX AI EXHAUSTIVE ROUTING MATRIX DIAGNOSTIC (POC){NC}")
    print(f"{CYAN}=============================================================================={NC}")
    print(f"[*] Target Project : {PROJECT_ID}")
    print(f"[*] Target Model   : {MODEL_ID}")
    print(f"[*] Total Tests    : {len(BASE_URLS) * len(LOCATIONS) * len(API_VERSIONS)}\n")

    results_matrix = []

    for base_url in BASE_URLS:
        for location in LOCATIONS:
            for api_version in API_VERSIONS:
                
                clean_url = base_url.replace("https://", "")
                print(f"[*] Testing -> URL: {clean_url:<40} | Loc: {location:<12} | API: {api_version}")
                
                try:
                    # Initialize client with the current topological permutation
                    client = genai.Client(
                        vertexai=True, 
                        project=PROJECT_ID, 
                        location=location,
                        http_options=HttpOptions(
                            base_url=base_url,
                            api_version=api_version
                        )
                    )

                    # Transmit Diagnostic Payload
                    response = client.models.generate_content(
                        model=MODEL_ID,
                        contents=PROMPT,
                    )

                    print(f"    [SUCCESS] 200 OK - Payload Accepted.\n")
                    results_matrix.append({
                        "url": clean_url,
                        "loc": location,
                        "api": api_version,
                        "status": "200 OK",
                        "detail": "SUCCESS"
                    })

                except APIError as e:
                    code = getattr(e, 'code', 'Unknown')
                    short_msg = getattr(e, 'message', str(e))[:80].replace('\n', ' ')
                    print(f"    [REJECTED] Code: {code} | {short_msg}...\n")
                    
                    results_matrix.append({
                        "url": clean_url,
                        "loc": location,
                        "api": api_version,
                        "status": str(code),
                        "detail": "API ERROR"
                    })

                except Exception as e:
                    short_err = str(e).split('\n')[0][:80]
                    
                    # Distinguish between API JSON errors and raw HTML firewall blocks
                    if "404" in short_err and "DOCTYPE html" in str(e):
                        status_str = "404 HTML"
                        detail_str = "GFE FIREWALL REJECTION"
                    else:
                        status_str = "ERROR"
                        detail_str = "SYSTEM ANOMALY"

                    print(f"    [FAILED] {status_str} | {short_err}...\n")
                    
                    results_matrix.append({
                        "url": clean_url,
                        "loc": location,
                        "api": api_version,
                        "status": status_str,
                        "detail": detail_str
                    })
                
                # Throttle execution to comply with API limits during rapid loop testing
                time.sleep(0.5)

    # ============================================================
    # PRINT CONSOLIDATED SUMMARY TABLE
    # ============================================================
    print(f"\n{CYAN}=============================================================================={NC}")
    print(f"{CYAN} DIAGNOSTIC MATRIX SUMMARY{NC}")
    print(f"{CYAN}=============================================================================={NC}")
    
    header = f"{'BASE URL':<42} | {'LOCATION':<12} | {'API':<7} | {'STATUS':<8} | {'RESULT'}"
    print(header)
    print("-" * 85)

    for r in results_matrix:
        if "200" in r['status']:
            row_color = GREEN
        else:
            row_color = RED

        row = f"{r['url']:<42} | {r['loc']:<12} | {r['api']:<7} | {r['status']:<8} | {r['detail']}"
        print(f"{row_color}{row}{NC}")
    
    print("\n[+] Diagnostic complete.")

if __name__ == "__main__":
    run_matrix_diagnostic()