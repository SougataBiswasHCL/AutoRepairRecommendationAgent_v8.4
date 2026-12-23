import json, os, urllib.request, subprocess
from pathlib import Path
from functools import lru_cache
BASE=Path(__file__).resolve().parent
CONFIG=json.loads((BASE/"config.yaml").read_text())
@lru_cache(maxsize=1)
def project():
    p=CONFIG.get("project") or os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("GOOGLE_CLOUD_PROJECT_ID") or os.getenv("DEVSHELL_PROJECT_ID")
    if p: return p
    try:
        import google.auth
        _,p=google.auth.default()
        if p: return p
    except Exception: pass
    try:
        p=subprocess.check_output(["gcloud","config","get-value","project"],text=True,stderr=subprocess.DEVNULL,timeout=5).strip()
        return p if p not in ("","(unset)") else ""
    except Exception: return ""
PROJECT=os.getenv("GOOGLE_CLOUD_PROJECT") or CONFIG.get("project","")
@lru_cache(maxsize=4)
def cloud_probe(p):
    try:
        from llm import complete
        result=complete("Cloud Vertex AI",[{"role":"system","content":"Reply OK."},{"role":"user","content":"Connectivity test only. No payment data."}])
        if not result: raise ValueError("Empty response")
        return True,"Gemini connected: "+CONFIG["model"]
    except Exception as e:
        return False,"Vertex AI connection failed: "+type(e).__name__+" — "+str(e)[:350]
def runtime(override=None):
    mode=(override or os.getenv("MERACA_MODE",CONFIG["mode"])).lower()
    cloud=any(os.getenv(k) for k in ("K_SERVICE","CLOUD_SHELL","CLOUD_SHELL_ENVIRONMENT","DEVSHELL_PROJECT_ID","GOOGLE_CLOUD_PROJECT"))
    allowed=os.getenv("MERACA_ALLOW_CLOUD",str(CONFIG["allow_cloud"])).lower()=="true"
    if mode=="cloud" or (mode=="auto" and cloud):
        if not allowed: return "Offline basic","Cloud transmission disabled in configuration"
        p=project()
        if not p: return "Offline basic","GCP project missing; set project in config.yaml"
        ok,detail=cloud_probe(p)
        return ("Cloud Vertex AI" if ok else "Offline basic"),detail
    if mode in ("auto","ollama"):
        try:
            with urllib.request.urlopen(CONFIG["ollama_url"]+"/api/tags",timeout=1) as r:
                names=[m["name"] for m in json.load(r)["models"]]
            if CONFIG["ollama_model"] in names: return "Local Ollama","Local model available"
        except Exception: pass
    return "Offline basic","No configured local model available" if mode!="offline" else "Offline explicitly selected"
