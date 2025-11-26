# Security & Environment Configuration

## Overview

This document outlines the security practices and environment configuration for the Smart Persona project.

## Environment Variables

All sensitive API keys and configuration values are stored in environment variables and **never** committed to the repository.

### Required Environment Variables

The following environment variables are **required** for the application to function:

- `OPENAI_API_KEY`: Your OpenAI API key for GPT models
- `REPLICATE_API_TOKEN`: Your Replicate API token for image generation
- `QDRANT_URL`: URL for your Qdrant vector database instance

### Optional Environment Variables

- `QDRANT_API_KEY`: API key for Qdrant Cloud (not needed for local development)
- `LANGCHAIN_API_KEY`: LangSmith API key for tracing and debugging
- `LANGCHAIN_TRACING_V2`: Enable/disable LangSmith tracing (default: false)
- `LANGCHAIN_PROJECT`: LangSmith project name (default: smart-persona)

## Setup Instructions

### 1. Create Your Environment File

Copy the example environment file and fill in your actual API keys:

```bash
cp .env.example .env
```

### 2. Add Your API Keys

Edit the `.env` file and replace the placeholder values with your actual API keys:

```bash
# Get your OpenAI API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-actual-openai-key-here

# Get your Replicate token from: https://replicate.com/account/api-tokens
REPLICATE_API_TOKEN=r8_your-actual-replicate-token-here

# For local development
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=

# Optional: LangSmith configuration
LANGCHAIN_TRACING_V2=false
LANGCHAIN_API_KEY=
```

### 3. Verify Configuration

The application uses `pydantic-settings` to automatically load environment variables from the `.env` file. The configuration is validated at startup.

## Security Best Practices

### ✅ DO

- **Keep `.env` file local**: The `.env` file is in `.gitignore` and should never be committed
- **Use `.env.example`**: Update `.env.example` when adding new environment variables (without actual values)
- **Rotate keys regularly**: Periodically rotate your API keys for security
- **Use different keys per environment**: Use separate API keys for development, staging, and production
- **Limit key permissions**: Use API keys with minimal required permissions

### ❌ DON'T

- **Never commit API keys**: Don't hardcode API keys in source code
- **Don't share `.env` files**: Don't share your `.env` file via email, Slack, or other channels
- **Don't use production keys in development**: Keep development and production credentials separate
- **Don't commit `.env` to git**: The `.gitignore` file prevents this, but always double-check

## File Exclusions

The `.gitignore` file is configured to exclude:

- **Environment files**: `.env`, `.env.local`, `.env.*.local`
- **Python bytecode**: `*.pyc`, `__pycache__/`
- **Virtual environments**: `venv/`, `env/`, `smart_persona_env/`
- **Secrets**: `*.key`, `*.pem`, `secrets/`, `credentials/`
- **IDE files**: `.vscode/`, `.idea/`
- **Testing artifacts**: `.pytest_cache/`, `.coverage`
- **Logs**: `*.log`, `logs/`

## Getting API Keys

### OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Navigate to API Keys section
4. Click "Create new secret key"
5. Copy the key (you won't be able to see it again)

### Replicate API Token

1. Visit [Replicate Account](https://replicate.com/account/api-tokens)
2. Sign in or create an account
3. Copy your API token or create a new one

### Qdrant (Optional - Cloud)

1. Visit [Qdrant Cloud](https://cloud.qdrant.io/)
2. Create a cluster
3. Copy the cluster URL and API key

### LangSmith (Optional)

1. Visit [LangSmith](https://smith.langchain.com/)
2. Sign in or create an account
3. Navigate to Settings → API Keys
4. Create a new API key

## Troubleshooting

### Missing Environment Variables

If you see an error like:

```
ValidationError: 1 validation error for Settings
OPENAI_API_KEY
  field required (type=value_error.missing)
```

This means a required environment variable is missing from your `.env` file.

### Invalid API Keys

If you receive authentication errors, verify that:

1. Your API keys are correctly copied (no extra spaces or newlines)
2. Your API keys are active and not expired
3. You have sufficient credits/quota for the service

## Support

For security concerns or questions, please refer to the main [README.md](../README.md) or open an issue in the repository.
