# Monolith Sovereign AI Architecture

A heavily localized, CAID-compliant, Meta-Harness-optimized sovereign AI stack. This open-source repository serves as the engine for the Monolith initiative.

## Roadmap Phases

1. **Phase 1: Local Sovereign Hardware Baseline**
   - Implements `inference_setup.sh` to scaffold `flash-moe`, Qwen3.5-397B-A17B weights with Q8_0/IQ3_XXS quantization.
2. **Phase 2: Agent OS Layer (Hermes)**
   - Extends the Hermes standard with 4 native profiles (Coder, Reviewer, Researcher, Orchestrator).
   - MCP Server bounds enterprise queries within a secure read-only capability.
3. **Phase 3: CAID-Based Development Swarm**
   - Manager Node utilizes generating dependency task graphs.
   - Worktree Manager provisions parallel Git Worktrees to eliminate lock-states.
   - Secure Reviewer Docker sandbox executes `pytest` over Subagent output.
4. **Phase 4: DSPy and Meta-Harness Loop**
   - Intentionally routes simple vs complex logic with BM25 & Semantic Embeddings.
   - OpenTraces backend log ingestion.
   - Proposer Cron detects and patches structural prompt degradation automatically.

## Quickstart

1. Run `bash scripts/inference_setup.sh` to download models and initialize hardware.
2. Ensure you have Python 3.11 installed. Run `pip install -r requirements.txt`.
3. Stand up the MCP server via `python src/mcp_server.py`.
4. Trigger the Proposer Loop via `python src/proposer_cron.py`.

## Testing

Tests are automatically executed within isolated worktrees via the Reviewer profile:
```bash
pytest tests/
```
