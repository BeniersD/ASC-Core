# ASC Security Policy

## 1. Identity and Access

- Enable MFA on all critical accounts.
- Apply least-privilege access.
- Never share personal access tokens.
- Use dedicated service identities where possible.

## 2. Secrets Management

- Never commit API keys or passwords.
- Store secrets in approved secret managers.
- Never expose secrets in logs.
- Rotate compromised credentials immediately.

## 3. Agent Permissions

- Agents operate with restricted permissions.
- No unrestricted repository administration.
- No autonomous production deployments.
- Pull requests require review.

## 4. Execution Security

- Execute generated code in isolated environments.
- Do not execute untrusted code in production.
- Restrict network access where possible.
- Validate external inputs.

## 5. Research Integrity

- Never fabricate scientific references.
- Verify DOI and publication metadata.
- Preserve research provenance.
- Distinguish hypotheses from verified results.

## 6. Human Oversight

Critical security, financial and production
decisions require human approval.

## 7. Incident Management

All security incidents must be documented,
investigated and resolved.
