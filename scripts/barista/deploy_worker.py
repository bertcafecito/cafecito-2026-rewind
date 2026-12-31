"""Deploy the Barista atomically with an encrypted binding and check runtime readiness."""
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
SERVICE = ROOT / "services/barista-api"
WRANGLER = "wrangler@4.177.0"


def validate_deployment_config(env):
    """Fail before deployment if any required credential or configuration is missing."""
    for name in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "GEMINI_API_KEY", "BARISTA_ENDPOINT"):
        if not env.get(name, "").strip():
            raise ValueError(f"Missing {name}. Configure the repository Actions secret or variable.")
    mode = env.get("ENABLE_LIVE")
    if mode not in ("true", "false"):
        raise ValueError("ENABLE_LIVE must be true or false.")
    endpoint = env["BARISTA_ENDPOINT"].rstrip("/")
    parsed = urlsplit(endpoint)
    if parsed.scheme != "https" or not parsed.hostname or parsed.path or parsed.query or parsed.fragment or parsed.username:
        raise ValueError("BARISTA_ENDPOINT must be an HTTPS Worker base URL.")
    return mode, endpoint


def deploy(env, run=subprocess.run):
    """Upload the secret as an encrypted Worker binding, not a plaintext --var."""
    mode, _ = validate_deployment_config(env)
    # NamedTemporaryFile has owner-only permissions and is removed even on failure.
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", encoding="utf-8") as secret_file:
        json.dump({"GEMINI_API_KEY": env["GEMINI_API_KEY"]}, secret_file)
        secret_file.flush()
        run(["npx", "--yes", WRANGLER, "deploy", "--var", f"BARISTA_ENABLED:{mode}",
             "--secrets-file", secret_file.name], cwd=SERVICE, env=dict(env), check=True)


def ready(payload, enabled):
    """Require the active version to report the expected mode and binding presence."""
    return (
        payload.get("state") == "healthy"
        and payload.get("deploymentCheck") == "credential-binding-v1"
        and payload.get("credentialsReady") is True
        and payload.get("liveEnabled") is enabled
    )


def verify(endpoint, enabled, opener=urlopen, sleep=time.sleep):
    """Poll public health without calling Gemini or exposing any credential values."""
    for attempt in range(6):
        try:
            with opener(endpoint + "/api/health", timeout=10) as response:
                payload = json.load(response)
            if ready(payload, enabled):
                print("Worker readiness verified: encrypted credential present and requested mode active.")
                return
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        if attempt < 5:
            sleep(5)
    raise RuntimeError("Worker health did not confirm the required credential and requested live mode. Review the active Worker version.")


def main():
    """Deploy, then fail the workflow if the active Worker cannot verify readiness."""
    mode, endpoint = validate_deployment_config(os.environ)
    deploy(os.environ)
    verify(endpoint, mode == "true")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        # Validation messages include binding names only; never print environment values.
        raise SystemExit(str(error)) from None
