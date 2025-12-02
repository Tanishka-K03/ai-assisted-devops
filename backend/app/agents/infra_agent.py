import re
from app.llm_adapter import LLMAdapter

class InfraAgent:
    def __init__(self, llm: LLMAdapter, audit):
        self.llm = llm
        self.audit = audit

    async def generate_k8s_yaml(self, nl_prompt: str, audit_id: int):
        prompt = f"""You are an assistant that generates Kubernetes YAML manifests.
User request: {nl_prompt}
Produce ONLY valid Kubernetes YAML (--- separated documents) wrapped in triple backticks.
Also provide a short JSON metadata explanation after YAML separated by '---EXPLAIN---'."""
        raw = await self.llm.generate(prompt)
        yaml_block = self._extract_yaml(raw)
        reasoning = self._extract_explain(raw)
        return yaml_block, reasoning

    def _extract_yaml(self, raw: str):
        # Extract first fenced code block if present
        if "```" in raw:
            parts = raw.split("```")
            # choose block that looks like yaml
            for p in parts:
                if p.strip().startswith("apiVersion") or "kind:" in p:
                    return p.strip()
            return parts[1].strip()
        # fallback: try to strip explain separator
        if '---EXPLAIN---' in raw:
            return raw.split('---EXPLAIN---')[0].strip()
        return raw

    def _extract_explain(self, raw: str):
        if '---EXPLAIN---' in raw:
            return raw.split('---EXPLAIN---')[-1].strip()
        return ""
