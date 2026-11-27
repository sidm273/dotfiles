#!/usr/bin/env --split-string=uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = ["cyclopts", "httpx", "rich"]
# ///
################
# Created/Changed using: Crush / GPT-6.1-sol
# HUMAN VERIFICATION: LGTM
################
"""Show API usage balances on demand using for provider.

Run ``./api_balance.py`` with the relevant API key exported in your environment.
Included credits, purchased credits, and reset times are printed as JSON.

References
----------
https://docs.ollama.com/api/balance.md
"""

import os

import httpx
from cyclopts import App
from rich.console import Console

app = App()
console = Console()
errors = Console(stderr=True)


def provider_url(name: str) -> str:
    providers_map = {
        "ollama": "https://ollama.com/api/balance",
    }
    return providers_map.get(name, "")


def check_env(env_var: str):
    api_key = os.environ.get(env_var, "").strip()
    if not api_key:
        errors.print(f"Set {env_var} before running this script.")
        raise SystemExit(1)
    return api_key


@app.default
def main(provider: str = "ollama") -> None:
    """Fetch and display the balance once, without hooks or polling."""
    api_key = check_env("OLLAMA_API_KEY")

    try:
        response = httpx.get(
            url=provider_url(provider),
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=15,
        )
        response.raise_for_status()
        console.print_json(data=response.json())
    except httpx.HTTPStatusError as error:
        status = error.response.status_code
        errors.print(f"Balance request failed (HTTP {status}).")
        if status == 429:
            retry_after = error.response.headers.get("Retry-After", "60")
            errors.print(f"Retry after {retry_after} seconds.", markup=False)
        raise SystemExit(1) from None
    except httpx.RequestError:
        errors.print("Unable to read balance. Check your connection.")
        raise SystemExit(1) from None
    except (ValueError, UnicodeError):
        errors.print("Provider returned an invalid JSON balance response.")
        raise SystemExit(1) from None


if __name__ == "__main__":
    app()
