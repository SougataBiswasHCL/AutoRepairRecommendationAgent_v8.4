# Auto Repair Recommendation Engine V8
Run from parent: `python -m streamlit run code/streamlit_app.py`.
Install `python -m pip install -r code/requirements.txt` if needed.
Tests: `python -m unittest discover -s code -p "test_*.py"`.
Configuration: code/config.yaml is JSON-compatible YAML. mode auto/offline/ollama/cloud.
Auto detects Cloud Run or Cloud Shell, otherwise probes local Ollama model, otherwise basic.
Cloud transmission is disabled by default. Enable only for authorized synthetic data:
set MERACA_ALLOW_CLOUD=true and GOOGLE_CLOUD_PROJECT to your project (Windows set; Linux export).
Cloud Shell: pip install -r code/requirements-cloud.txt; gcloud auth application-default login if needed;
export MERACA_ALLOW_CLOUD=true GOOGLE_CLOUD_PROJECT=YOUR_PROJECT MERACA_MODE=cloud
python -m streamlit run code/streamlit_app.py --server.port=8080 --server.address=0.0.0.0
Use Cloud Shell web preview port 8080.
Cloud Run: from code directory deploy with gcloud run deploy meraca-v6 --source . --region YOUR_REGION --no-allow-unauthenticated --set-env-vars MERACA_MODE=cloud,MERACA_ALLOW_CLOUD=true,GOOGLE_CLOUD_PROJECT=YOUR_PROJECT
Enable Vertex AI API and grant runtime service account appropriate Vertex AI permissions. Use approved IAM and data handling.
Cloud Run local SQLite is ephemeral and not shared across instances; use durable database before production. MERACA_FEEDBACK_DB can point to an existing writable local database path. Existing local feedback must be copied separately if needed.
Ollama: install and pull qwen2.5:3b before going offline; start Ollama. Auto detects the installed model.
Basic mode has no LLM; structured + lexical historical retrieval and deterministic guidance. LLM modes use dynamic field selection, generated guidance and contextual chat. No vector embedding index. LLM errors fall back visibly. Historical evidence is synthetic/reconstructed, not authorized reference data. No payment modification or approval. Browser and live model/cloud tests pending.
Testing: upload either file under testing; submit multiple Ask questions, inspect history, accept/reject and confirm dashboard remains visible.


V7: compact cards, execution override, paginated matching cases, unseen exception LLM guidance. Matching uses same exception, shared error code or failed field with attribute overlap; not semantic embeddings. Cloud Shell/Run choices request Vertex, not a deployment. Browser and live models untested. Offline basic is limited. Historical evidence sent to LLM is bounded to first three cases.

V8: color-coded transaction tiles, gradient section headers, chat styling, compact health status, Cloud Shell project detection. Existing retrieval and LLM behavior retained.
Cloud Shell setup (synthetic data only):
  gcloud config get-value project
  gcloud services enable aiplatform.googleapis.com
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install -r code/requirements-cloud.txt
  export GOOGLE_CLOUD_PROJECT="$(gcloud config get-value project)"
  export MERACA_ALLOW_CLOUD=true
  export MERACA_MODE=cloud
  python -m streamlit run code/streamlit_app.py --server.address=0.0.0.0 --server.port=8080
Use Web Preview port 8080. Select GCP Cloud Shell in sidebar if auto detection falls back.
If ADC missing, run gcloud auth application-default login subject to organization policy.
Model is gemini-2.5-flash, location global, configurable in config.yaml. Verify model availability and IAM (Vertex AI User) in your project. No live cloud or browser validation performed.


## V8.1
Cloud is enabled in config.yaml for authorized synthetic demonstration data only. Set allow_cloud false before using unapproved data. The project setting can be left empty for automatic discovery, or set explicitly. No manual exports needed. Cloud connectivity is tested with a non-payment prompt; credentials and Vertex AI access are still required. Use Recheck AI connection after fixing access.
Feedback History shows SQLite location, decision counts, record IDs and CSV export. Preserve your existing feedback.sqlite when upgrading; schema migration adds columns without deleting rows. Cloud Shell uses SQLite; Cloud Run requires a durable managed database for production. Operator acceptance is not verified repair success.
Talk to your AI Agent uses the active LLM and recent conversation history; basic mode is limited.


V8.2: structured recommendation responses validated and retried using plain-text JSON; recommendation source shown. Preserve your existing feedback.sqlite and config.yaml when updating. 17 backend tests passed; live Vertex AI not tested.
