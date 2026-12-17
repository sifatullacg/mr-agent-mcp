# Security Policy

## Supported Versions

The following versions of `mr-agent-mcp` are currently supported with security updates:

| Version | Supported |
| ------- | --------- |
| 1.x.x   | ✅ |
| < 1.0.0 | ❌ |

---

## Reporting a Vulnerability

If you discover a security vulnerability in `mr-agent-mcp`, please report it responsibly.

### Please do not
- Open a public GitHub issue for security vulnerabilities
- Share exploit details publicly before a fix is available

### Please include
When reporting a vulnerability, include as much of the following as possible:

- A clear description of the issue
- Steps to reproduce the problem
- A proof of concept, if available
- The affected version or commit
- Any suggested mitigation or fix

### How to report
Please report security issues by contacting the maintainer privately:

- GitHub: open a private security advisory if enabled
- Email: `sifatasraf95@gmail.com`

If you have not set up a dedicated security email yet, replace the email above with your real contact address before publishing.

### Response process
After receiving a report, we will aim to:

- Acknowledge receipt within **3–7 days**
- Investigate and validate the issue
- Work on a fix as quickly as possible
- Release a patch if the report is confirmed
- Credit the reporter, if they would like to be acknowledged

### Scope
This policy applies to:

- The MCP server code in this repository
- Authentication and API handling logic
- Tool, resource, and prompt behavior that may impact security

This policy does **not** cover:

- Vulnerabilities in third-party dependencies
- Misconfiguration of your local environment
- Issues in external services connected to Mr AGENT unless caused directly by this repository

---

## Security Best Practices for Users

If you deploy or use this MCP server, follow these recommendations:

- Store secrets in environment variables, not in source code
- Never commit `.env` files, API keys, or tokens
- Use least-privilege API credentials
- Restrict access to internal APIs and local services
- Review logs to ensure no sensitive data is exposed
- Keep dependencies updated regularly

---

## Disclosure Policy

We prefer responsible disclosure. Please allow time for investigation and remediation before publicly disclosing any vulnerability.
