# Security Policy

## Supported Versions

We currently support the following versions with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in Telecom AI Copilot, please report it responsibly.

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, email the maintainers at:

**security@telecom-ai-copilot.example.com** (replace with real contact when you have one)

Or use GitHub's private vulnerability reporting feature (Security tab → Report a vulnerability) if the repository is public.

### What to Include

Please include as much of the following information as possible:

- Type of issue (e.g., buffer overflow, SQL injection, cross-site scripting, etc.)
- Full paths of source file(s) related to the manifestation of the issue
- The location of the affected source code (tag/branch/commit or direct URL)
- Any special configuration required to reproduce the issue
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the issue, including how an attacker might exploit it

### Response Timeline

- We will acknowledge receipt of your report within **48 hours**.
- We will provide a more detailed response within **7 days** confirming the vulnerability and our plans for a fix.
- We aim to release a fix or mitigation as quickly as possible, depending on complexity. We will keep you informed of progress.
- Once a fix is released, we will publicly credit you (unless you prefer to remain anonymous) in the release notes and/or security advisory.

## Responsible Disclosure

We follow responsible disclosure practices. We ask that you:

- Give us reasonable time to investigate and mitigate an issue before making any information public.
- Avoid using the vulnerability to attack or exfiltrate data from our systems or users.
- Do not perform actions that could cause denial of service, data destruction, or other harm.

## Scope

This policy applies to the core application code in this repository, including:

- Backend (FastAPI + LangGraph agents, research tools, safety layers)
- Frontend (Next.js application)
- Infrastructure as code (Kubernetes, Terraform)
- Documentation and example configurations

It does **not** cover:
- Third-party dependencies (report those to their respective projects)
- Issues in your own deployment or configuration
- Social engineering or physical attacks

## Known Security Considerations (Current Architecture)

- The system is designed to **never store or transmit real user PII** to LLMs (PII masking is applied before any LLM call).
- All recommendations are grounded in public/visible carrier data + curated seed with explicit citations. The system has strong guardrails against hallucination.
- Research tools only fetch public pages and use strict "verified facts only" prompts.
- The chat endpoint has resilient fallbacks that still return high-quality, cited recommendations even if LLM or research components are unavailable.
- We use per-session caching for research results to reduce external calls.

If you find a way to bypass these controls (e.g., prompt injection that leads to leaking internal state, or research that can be tricked into returning fabricated data), we consider that a valid security report.

## Updates to This Policy

We may update this Security Policy from time to time. The current version will always be available in this file in the repository.

Thank you for helping keep Telecom AI Copilot and its users safe.
