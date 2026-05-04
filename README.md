# Vertex AI: Exhaustive Multi-Region Routing Diagnostic (PoC)

> **⚠️ PROOF OF CONCEPT & LIABILITY DISCLAIMER**  
> This repository is provided strictly as a conceptual Proof of Concept (PoC) to illustrate the dynamic multi-region routing mechanism. It is **not** intended for production use as-is. Organizations must conduct their own load testing, security audits, and error-handling implementations before adapting this architectural logic into a live production environment.

## Executive Summary
Enterprise workloads deployed to a single Google Cloud region (e.g., `us-central1`) are strictly bound to the hardware capacity of that specific data center. During periods of high utilization, customers frequently encounter `429 RESOURCE_EXHAUSTED` errors despite having sufficient project-level quota. 

The standard mitigation is to utilize global load balancing. However, for organizations with strict **Data Residency and Compliance mandates**, data cannot legally leave the United States. 

This repository provides an automated, containerized **Network Topology Matrix**. It programmatically tests every combination of Base URLs, Logical Locations, and API Versions against the Vertex AI Gateway. 

**The Objective:** To empirically identify the exact SDK configuration required to leverage the high-availability "US Multi-Region" hardware pool (eliminating 429 errors) while strictly maintaining US data residency.

---

## Diagnostic Results & The Architectural Solution
The diagnostic matrix reveals that custom regional subdomains (e.g., `us-aiplatform`) frequently return `404 Not Found` depending on the API version and model selected. 

The empirical solution for US Multi-Region failover is to utilize the standard Global Load Balancer combined with the `us` logical location identifier:
* **Base URL:** `https://aiplatform.googleapis.com`
* **Location:** `us`

By passing `location="us"`, the Google Front End (GFE) dynamically routes the inference payload to any available idle GPU across all US-based data centers (Iowa, Oregon, Virginia, etc.), bypassing localized single-region stockouts. The `us` tag simultaneously acts as a cryptographic boundary, ensuring the data never traverses outside the United States.

---

## Model Strategy & Lifecycle Advisory
When implementing this routing architecture, model versioning is critical. 

> **CAUTION: Model Availability Cutoff**
> As of March 6, 2026, `gemini-2.0-flash-001` and `gemini-2.0-flash-lite-001` are only available for existing customers. This includes both model serving and Provisioned Throughput. New projects must use `gemini-2.5-flash`, `gemini-2.5-flash-lite`, or more recent releases.

Because multi-region endpoints strictly rely on stable, globally propagated models, this diagnostic explicitly utilizes `gemini-2.5-flash` to ensure compliance with Google's latest lifecycle policies.

### Known Multi-Region Limitations
While the multi-region endpoint provides superior availability, please note the following architectural limitations when bypassing specific regional endpoints:
* Tuning is not supported.
* Batch prediction for Anthropic and OpenMaaS models is not supported.
* Retrieval-augmented generation (RAG) corpus creation is restricted (though RAG inference requests remain supported).

---

## Tech Stack
* **Language:** Python 3.11
* **SDK:** `google-genai` (Modern Vertex AI Client)
* **Infrastructure:** Docker (Stateless, Immutable Containerization)

---

## Execution Guide (Docker)
To ensure a pristine testing environment without localized dependency conflicts, this diagnostic is fully containerized.

### 1. Authenticate the Environment
The container requires valid Google Cloud credentials to authorize the Vertex AI API calls. To securely pass your identity to Docker, we will generate an Application Default Credentials (ADC) file directly in this folder.

Execute the following commands in your terminal:
```bash
# 1. Instruct gcloud to output credentials locally
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/local_keys.json"

# 2. Authenticate against your specific GCP Project
gcloud auth application-default login --project=YOUR_PROJECT_ID
```
(Note: For security purposes, this repository's .gitignore file explicitly blocks local_keys.json to prevent accidental credential leakage).

### 2. Build the Diagnostic Image
Compile the stateless container.
```bash
docker build -t vertex-routing-diagnostic .
```

### 3. Execute the Matrix
This command securely mounts your local GCP credentials into the container as a read-only volume, ensuring the script can authenticate dynamically without hardcoded keys.

```bash
docker run --rm \
  -v $(pwd)/local_keys.json:/tmp/adc.json:ro \
  -e GOOGLE_APPLICATION_CREDENTIALS=/tmp/adc.json \
  vertex-routing-diagnostic
```

### Expected Output
The script will output an ASCII table mapping the exact `HTTP 200 OK` and `HTTP 404` responses across 24 distinct architectural permutations, providing mathematical proof of the correct routing configuration.

Official Documentation & References
This architecture was engineered and validated using the following official Google Cloud resources:

- **Vertex AI Locations & US Data Residency:** [Generative AI Locations (United States)](https://www.google.com/url?sa=E&q=https%3A%2F%2Fdocs.cloud.google.com%2Fvertex-ai%2Fgenerative-ai%2Fdocs%2Flearn%2Flocations%23united-states)
- **Model Versioning & Lifecycle:** [Latest Stable Model Versions](https://www.google.com/url?sa=E&q=https%3A%2F%2Fdocs.cloud.google.com%2Fvertex-ai%2Fgenerative-ai%2Fdocs%2Flearn%2Fmodel-versions%23latest-stable)
- **Vertex AI REST API & Service Endpoints:** [REST API Reference & Discovery Documents](https://www.google.com/url?sa=E&q=https%3A%2F%2Fdocs.cloud.google.com%2Fvertex-ai%2Fdocs%2Freference%2Frest)
