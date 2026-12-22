import os
import re
import subprocess
import logging
import shutil
from pathlib import Path

from bedrock_agentcore import BedrockAgentCoreApp
from strands import Agent, tool
from strands.models import BedrockModel

logger = logging.getLogger(__name__)
app = BedrockAgentCoreApp()
REPO = Path(__file__).resolve().parent
MARKETS = {"US", "CA", "MX", "GB", "DE", "FR", "IT", "ES", "JP", "AU"}

@tool
def get_amazon_reviews(asin: str, market: str = "UK", limit: int = 100) -> str:
    """Fetch and analyse Amazon product reviews by ASIN.

    Args:
        asin: Ten-character Amazon product ASIN.
        market: Amazon marketplace code, for example US or GB.
        limit: Maximum number of reviews, from 1 to 1000.
    """
    asin = asin.strip().upper()
    market = market.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{10}", asin):
        return "Invalid ASIN: expected 10 letters or digits."
    if market not in MARKETS:
        return "Unsupported market. Choose one of: " + ", ".join(sorted(MARKETS))
    if not isinstance(limit, int) or not 1 <= limit <= 1000:
        return "limit must be an integer from 1 to 1000."
    if not (REPO / "voc.sh").exists():
        return "Review library missing: run prepare.sh before deploying."

    command = [
        "bash",
        "voc.sh",
        asin,
        "--limit",
        str(limit),
        "--market",
        market
    ]


    logger.info("Working directory: %s", REPO)
    logger.info("Bash executable: %s", shutil.which("bash"))
    logger.info("Command: %s", command)
    logger.info(
        "VOC_API_KEY configured: %s",
        bool(os.getenv("VOC_API_KEY"))
    )
    
    try:
        result = subprocess.run(
            ["bash", "voc.sh", asin, "--limit", str(limit), "--market", market],
            encoding="utf-8", cwd=str(REPO), capture_output=True, text=True, timeout=240,
            env=os.environ.copy(), check=False,
        )
    except subprocess.TimeoutExpired:
        return "Review analysis timed out after 240 seconds."

    print("STDOUT:", repr(result.stdout))
    print("STDOUT:", repr(result.stdout))
    if result.returncode:
        return "Review analysis failed: " + (result.stderr or result.stdout)[-1500:]
    return result.stdout[-60000:] or "Review tool returned no output."

model = BedrockModel(
    model_id=os.getenv("BEDROCK_MODEL_ID", "qwen.qwen3-next-80b-a3b"),
    region_name=os.getenv("AWS_REGION", "eu-west-2"),
    temperature=0.2,
)
agent = Agent(
    model=model,
    tools=[get_amazon_reviews],
    system_prompt=("You analyse Amazon customer reviews. Use get_amazon_reviews for ASIN "
                   "requests. Ground every finding in tool results; never invent review data. When summarising always use "
                   "body of the returned resposnes."),
)

@app.entrypoint
def invoke(payload: dict):
    prompt = payload.get("prompt") if isinstance(payload, dict) else None
    if not isinstance(prompt, str) or not prompt.strip():
        return {"error": "Provide a non-empty prompt string."}
    return {"response": str(agent(prompt))}

if __name__ == "__main__":
    app.run()
