import os
import glob
import json
import ast

def haal_functie_signaturen() -> list[dict]:
    modules = []
    gezien: set[str] = set()
    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)
        tid = spec.get("task_id")
        fn = spec.get("function_name", tid)
        if fn in gezien:
            continue
        gezien.add(fn)
        src_pad = f"src/{fn}.py"
        audit_pad = f"provenance/{tid}_audit.json"
        if not (os.path.exists(src_pad) and os.path.exists(audit_pad)):
            continue
        with open(audit_pad, "r", encoding="utf-8") as af:
            if json.load(af).get("release_decision") != "ADMITTED":
                continue
        with open(src_pad, "r", encoding="utf-8") as cf:
            code = cf.read()
        try:
            boom = ast.parse(code)
            for node in boom.body:
                if isinstance(node, ast.FunctionDef) and node.name == fn:
                    args = [a.arg for a in node.args.args]
                    modules.append({
                        "function_name": fn,
                        "args": args,
                        "goal": spec.get("goal", "")
                    })
                    break
        except Exception:
            continue
    return modules

def genereer_cloud_infrastructuur():
    os.makedirs("deploy", exist_ok=True)
    modules = haal_functie_signaturen()

    # 1. Genereer PostgreSQL Schema (deploy/schema.sql)
    schema_sql = """-- ASC-Core Autonomous PostgreSQL Database Schema
CREATE TABLE IF NOT EXISTS asc_provenance_records (
    id SERIAL PRIMARY KEY,
    task_id VARCHAR(64) UNIQUE NOT NULL,
    function_name VARCHAR(128) NOT NULL,
    criticality_tier VARCHAR(8) NOT NULL,
    release_decision VARCHAR(32) NOT NULL,
    big_o_complexity VARCHAR(32),
    mutation_score_pct NUMERIC(5,2),
    record_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS asc_api_executions (
    id BIGSERIAL PRIMARY KEY,
    endpoint_name VARCHAR(128) NOT NULL,
    input_payload JSONB NOT NULL,
    output_result JSONB NOT NULL,
    execution_ms NUMERIC(10,3),
    executed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_exec_endpoint ON asc_api_executions(endpoint_name);
"""
    with open("deploy/schema.sql", "w", encoding="utf-8") as sf:
        sf.write(schema_sql)

    # 2. Genereer FastAPI REST Service (deploy/api_server.py)
    imports = "\n".join(f"from src.{m['function_name']} import {m['function_name']}" for m in modules)
    endpoints = []
    for m in modules:
        fn = m["function_name"]
        endpoints.append(f"""
@app.post("/api/v1/{fn}", summary="{fn}")
def endpoint_{fn}(payload: dict = Body(...)):
    \"\"\"{m['goal']}\"\"\"
    try:
        res = {fn}(**payload)
        return {{"status": "ok", "function": "{fn}", "result": res}}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
""")

    api_code = f"""\"\"\"
ASC-Core Autonomous Cloud REST API (FastAPI + OpenAPI)
Automatisch gegenereerd vanuit formeel geverifieerde modules in src/
\"\"\"
import os
import sys
from fastapi import FastAPI, Body, HTTPException

sys.path.insert(0, os.getcwd())
{imports}

app = FastAPI(
    title="ASC-Core Autonomous Software Company API",
    description="Formeel geverifieerde (Z3 + Bandit + Big-O + Chaos QA) reken- en bedrijfsmodules.",
    version="2.0.0"
)

@app.get("/health")
def health_check():
    return {{"status": "healthy", "active_endpoints": {len(modules)}}}

{"".join(endpoints)}
"""
    with open("deploy/api_server.py", "w", encoding="utf-8") as af:
        af.write(api_code)

    print(f"SUCCESS: Cloud REST API ({len(modules)} endpoints) en PostgreSQL schema gegenereerd in deploy/")

if __name__ == "__main__":
    genereer_cloud_infrastructuur()
