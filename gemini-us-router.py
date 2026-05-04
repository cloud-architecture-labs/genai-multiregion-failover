"""
==============================================================================
VERTEX AI REFERENCE ARCHITECTURE (US MULTI-REGION POOL)
==============================================================================
DISCLAIMER:
This module serves strictly as a conceptual Proof of Concept (PoC) for 
resolving '429 RESOURCE_EXHAUSTED' errors while maintaining strict US Data 
Residency. It is provided for illustrative and diagnostic purposes only. 
Organizations must conduct their own load testing, security reviews, and 
error-handling implementations before adapting this logic for production use.

THE ARCHITECTURAL SOLUTION:
Empirical diagnostic testing proves that relying on the SDK's default routing 
for the 'us' location results in a 404 Publisher Model error when using newer 
models like gemini-2.5-flash. 

To achieve US-wide load balancing (High Availability) and US Data Residency 
(Compliance), we explicitly force the physical routing to the global endpoint 
'aiplatform.googleapis.com' using the 'v1' API, while passing the logical 
location 'us' to trap the data processing within the United States borders.
==============================================================================
"""

import sys
from google import genai
from google.genai.errors import APIError
from google.genai.types import HttpOptions

# ============================================================
# TARGET CONFIGURATION
# ============================================================
# Ensure this matches the GCP project where Vertex AI is enabled
PROJECT_ID = "your-target-project-id"

# Logical Location: Ensures data residency is trapped within the US
LOCATION = "us" 

# Target Model: Gemini 2.5 Flash
MODEL_ID = "gemini-2.5-flash" 

# The proven "Golden Path" endpoint derived from the Exhaustive Matrix
BASE_URL = "https://aiplatform.googleapis.com"
API_VERSION = "v1"

PROMPT = "Explain the difference between regional and multi-region cloud deployment."

# Terminal Aesthetics (Professional Output)
CYAN = '\033[0;36m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
NC = '\033[0m'

def execute_inference():
    print(f"{CYAN}============================================================{NC}")
    print(f"{CYAN} VERTEX AI: US MULTI-REGION INFERENCE (POC){NC}")
    print(f"{CYAN}============================================================{NC}")
    print(f"[*] Target Project   : {PROJECT_ID}")
    print(f"[*] Logical Location : {LOCATION} (US Data Residency Enforced)")
    print(f"[*] Physical Routing : {BASE_URL} (Global Load Balancer)")
    print(f"[*] Target API Path  : {API_VERSION}")
    print(f"[*] Target Model     : {MODEL_ID}\n")

    try:
        # 1. INITIALIZE SDK WITH EXPLICIT HTTP OPTIONS
        print("[+] Initializing Google GenAI Client...")
        print("[+] Establishing secure connection to the Global Load Balancer...")
        
        client = genai.Client(
            vertexai=True, 
            project=PROJECT_ID, 
            location=LOCATION,
            http_options=HttpOptions(
                base_url=BASE_URL,
                api_version=API_VERSION
            )
        )

        # 2. TRANSMIT PAYLOAD
        print(f"[+] Transmitting payload to {MODEL_ID}...")
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=PROMPT,
        )

        # 3. OUTPUT RESOLUTION
        print(f"\n{GREEN}[SUCCESS] Inference Payload Accepted & Processed.{NC}")
        print(f"{CYAN}--- RESPONSE ---{NC}")
        print(response.text.strip())
        print(f"{CYAN}----------------{NC}\n")

    except APIError as e:
        # Gracefully handle API-specific rejections
        code = getattr(e, 'code', 'Unknown')
        message = getattr(e, 'message', str(e))
        
        print(f"\n{RED}[-] API REJECTION INTERCEPTED.{NC}")
        print(f"{YELLOW}Status Code: {code}{NC}")
        print(f"{YELLOW}Detailed Message: {message}{NC}\n")
        sys.exit(1)

    except Exception as e:
        # Catch local execution errors
        print(f"\n{RED}[-] LOCAL SYSTEM ANOMALY INTERCEPTED.{NC}")
        print(f"{YELLOW}Detailed Exception: {e}{NC}")
        print(f"{YELLOW}Ensure you have authenticated via: gcloud auth application-default login{NC}\n")
        sys.exit(1)

if __name__ == "__main__":
    execute_inference()