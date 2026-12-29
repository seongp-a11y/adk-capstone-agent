# Infrastructure & Secret Injection (Synthetic)

- `main.tf`: Provisions a Secret Manager secret reference (`capstone-agent-api-key`) without hardcoding credentials.
- Runtime environments should inject secrets via Secret Manager / IAM bindings rather than committing `.env` files.
