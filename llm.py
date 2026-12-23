import json, urllib.request
from config import CONFIG, project
def complete(mode,messages,json_output=False):
    if mode=="Local Ollama":
        payload={"model":CONFIG["ollama_model"],"messages":messages,"stream":False,"options":{"temperature":0,"num_ctx":8192}}
        if json_output: payload["format"]="json"
        req=urllib.request.Request(CONFIG["ollama_url"]+"/api/chat",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=CONFIG["timeout"]) as r: return json.load(r)["message"]["content"]
    if mode=="Cloud Vertex AI":
        import os
        if os.getenv("MERACA_ALLOW_CLOUD",str(CONFIG["allow_cloud"])).lower()!="true": raise PermissionError("Cloud disabled")
        from google import genai
        from google.genai import types
        client=genai.Client(vertexai=True,project=project(),location=CONFIG["location"])
        cfg=types.GenerateContentConfig(temperature=0,system_instruction=messages[0]["content"],response_mime_type="application/json" if json_output else "text/plain")
        response=client.models.generate_content(model=CONFIG["model"],contents=[types.Content(role="model" if m["role"]=="assistant" else "user",parts=[types.Part.from_text(text=m["content"])]) for m in messages[1:]],config=cfg)
        text=response.text
        if not isinstance(text,str) or not text.strip():
            raise ValueError("Vertex AI returned no usable text")
        return text
    raise ValueError("No LLM in offline basic mode")
