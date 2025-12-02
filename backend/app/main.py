from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.llm_adapter import LLMAdapter
from app.agents.infra_agent import InfraAgent
from app.executor import Executor
from app.audit import Audit

# -------------------------------------------------------
# APP INIT
# -------------------------------------------------------
app = FastAPI(title="AI-Assisted DevOps Orchestrator")

# -------------------------------------------------------
# CORS FIX (Required for frontend to connect)
# -------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Allow all frontend origins
    allow_credentials=True,
    allow_methods=["*"],          # Allow all HTTP methods
    allow_headers=["*"],          # Allow all headers
)

# -------------------------------------------------------
# INITIALIZE COMPONENTS
# -------------------------------------------------------
llm = LLMAdapter()   # Uses OpenAI or fallback
audit = Audit("audit.db")
executor = Executor(dry_run=True)
infra_agent = InfraAgent(llm, audit)

# -------------------------------------------------------
# REQUEST MODEL
# -------------------------------------------------------
class NLRequest(BaseModel):
    user: str
    prompt: str
    execute: bool = False


# -------------------------------------------------------
# ROUTES
# -------------------------------------------------------

@app.post("/infra/generate")
async def generate_infra(req: NLRequest):
    prompt = req.prompt

    audit_id = audit.create_entry(
        user=req.user,
        prompt=prompt,
        stage="prompt_received"
    )

    try:
        # 1. Generate Kubernetes YAML + reasoning
        generated_yaml, reasoning = await infra_agent.generate_k8s_yaml(
            prompt,
            audit_id
        )

        audit.update(audit_id, "generated", {
            "yaml": generated_yaml,
            "reasoning": reasoning
        })

        # 2. Validate YAML in dry-run mode
        valid, messages = executor.validate_k8s_yaml(generated_yaml)

        audit.update(audit_id, "validated", {
            "valid": valid,
            "messages": messages
        })

        return {
            "audit_id": audit_id,
            "yaml": generated_yaml,
            "valid": valid,
            "validation_messages": messages
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/audit/approve/{audit_id}")
async def approve(audit_id: int):
    audit.approve(audit_id)
    return {"audit_id": audit_id, "approved": True}


@app.post("/infra/apply")
async def apply_infra(payload: dict):
    audit_id = payload.get("audit_id")
    entry = audit.get(audit_id)

    if not entry or not entry.get("yaml"):
        raise HTTPException(status_code=400, detail="No YAML found for audit_id")

    # Enforce safe policy
    if not entry.get("approved"):
        raise HTTPException(status_code=403, detail="Action not approved")

    result = executor.apply_k8s_yaml(entry["yaml"])

    audit.update(audit_id, "applied", {"result": result})

    return {"audit_id": audit_id, "result": result}
