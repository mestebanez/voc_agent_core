# Amazon review Strands agent for AgentCore Runtime

This is an **overlay** for the AWS AgentCore CLI `agent-python-strands` template, not a self-contained deployable ZIP. It deliberately does not contain a copy of the third-party GitHub repository. `prepare.sh` fetches that repository and includes it in the agent package before deployment.

## Setup (Linux / macOS)

Prerequisites: AWS credentials, Node.js 20.12+, Python 3.10+, `uv`, `git`, and permissions to deploy AgentCore and invoke Bedrock.

```bash
npm install -g @aws/agentcore
export AWS_REGION=eu-west-2
agentcore create --name AmazonReviewAgent --template agent-python-strands
cd AmazonReviewAgent
# Extract this ZIP into the generated project root, overwriting app/agent/main.py.
bash prepare.sh
```

Set `BEDROCK_MODEL_ID` to a model ID or inference profile available to your account in `eu-west-2`. Set `VOC_API_KEY` to your Shulex VOC API key. **Both variables must be configured for the deployed Runtime**, not just your terminal. Configure these in the generated AgentCore Runtime deployment configuration or its AWS console settings; use Secrets Manager for the API key in production. The execution role must have Bedrock invocation permissions. The Runtime needs outbound internet access to Shulex.

```bash
agentcore deploy
agentcore invoke --runtime agent --payload '{"prompt":"Analyse 100 Amazon reviews for ASIN B08N5WRWNW in the US marketplace."}'
```

## Notes
- No MCP server, gateway, ALB or certificate is used.
- The tool calls the upstream `voc.sh` implementation via subprocess. This is not a direct Python-tool port.
- The original repository and its scripts have not been integration-tested in AgentCore here. Review its dependencies, paths, script behavior, and license before production deployment.
- If the generated template has a different entrypoint or packaging layout, adapt `app/agent/main.py` and dependency location accordingly.
- Review requests may take tens of seconds. The tool subprocess timeout is 240 seconds; configure Runtime/client timeouts accordingly.
- `extract_listing_improvements` is not included; upstream uses a separate Anthropic key for that function.
