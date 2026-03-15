# LLM Testing Handover Guide

Welcome! This document explains how to test the SANGAT application with various Large Language Model (LLM) providers, including DeepSeek, OpenAI, Qwen, and locally hosted models.

The system is designed with a unified HTTP client that uses the standard OpenAI API format. This means you can plug in almost any modern LLM provider or local LLM server just by changing the configuration!

## 1. How Configuration Works
All LLM configuration is managed in `llm_config.json` at the root of the project.

The active provider is determined by the `"active_provider"` key in this JSON file. The application will look for credentials and settings for that provider under the `"providers"` object.

**Note on API Keys:** 
For security, the application will check environment variables for API keys first, in the format `{PROVIDER}_API_KEY` (e.g., `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`). If the environment variable isn't found, it will fall back to the `"api_key"` value in `llm_config.json`.

## 2. Testing Different Providers

To test a different provider, you simply need to:
1. Add their configuration under `"providers"` in `llm_config.json`.
2. Change `"active_provider"` to match the new provider's key.

Here are the specific configurations for the requested providers. Add these to the `"providers"` dictionary in `llm_config.json`:

### OpenAI
```json
"openai": {
    "api_key": "sk-your-openai-key-here",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4-turbo"
}
```

### DeepSeek
DeepSeek provides an OpenAI-compatible API.
```json
"deepseek": {
    "api_key": "sk-your-deepseek-key-here",
    "base_url": "https://api.deepseek.com",
    "model": "deepseek-chat"
}
```

### Qwen (via DashScope / Aliyun)
Qwen models hosted on Alibaba Cloud DashScope also support the OpenAI API format.
```json
"qwen": {
    "api_key": "sk-your-dashscope-key-here",
    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": "qwen-max"
}
```

### Locally Hosted LLMs (Ollama)
If you are running Ollama locally, you don't need a real API key.
```json
"ollama": {
    "api_key": "none",
    "base_url": "http://localhost:11434/v1",
    "model": "llama3"
}
```
*Note: Make sure Ollama is actually running and you have pulled the `llama3` model (`ollama run llama3`).*

### Locally Hosted LLMs (LM Studio / vLLM)
If you're using LM Studio or vLLM, they automatically spin up an OpenAI-compatible local server.
```json
"local": {
    "api_key": "none",
    "base_url": "http://localhost:1234/v1",  // Default for LM Studio
    "model": "local-model-name"
}
```

## 3. Example `llm_config.json` Setup

If you want to test DeepSeek, your `llm_config.json` should look like this:

```json
{
    "active_provider": "deepseek",
    "providers": {
        "openai": {
            "api_key": "YOUR_OPENAI_API_KEY",
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-4-turbo"
        },
        "deepseek": {
            "api_key": "sk-your-deepseek-key",
            "base_url": "https://api.deepseek.com",
            "model": "deepseek-chat"
        },
        "mock": {
            "api_key": "",
            "base_url": "",
            "model": "mock-model"
        }
    },
    "generation": {
        "max_tokens": 1500,
        "temperature": 0.2
    }
}
```

## 4. Verification

Once the config is updated, you can verify it directly by running the test script. 

Ensure your virtual environment is activated and you are in the project root, then run:
```bash
python scripts/test_llm.py
```

This script will:
1. Connect to the local `case_store` database.
2. Fetch a random test case.
3. Automatically initialize the `SARGenerator` with your currently configured provider from `llm_config.json`.
4. Run the generation process and print the drafted SAR to your terminal.

If the setup is correct, you should see `⏳ Generating SAR Draft...` followed by the markdown output of the SAR report!

Enjoy testing!
