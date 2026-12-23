
import streamlit as st
from engine import *
from config import runtime
from intelligence import recommend


def main():
    from ask_assistant import answer
    st.set_page_config(page_title="Auto Repair Recommendation Engine",layout="wide")
    st.markdown("""<style>
    [data-testid="stAppViewContainer"] {background: linear-gradient(135deg,#e8f1fb,#f7fafc);}
    [data-testid="stSidebar"] {background:linear-gradient(180deg,#dbeafe,#e8f5f3);}
    [data-testid="stMetric"] {background:white;border:1px solid #cbdcf0;border-radius:12px;padding:14px;}
    [data-testid="stVerticalBlockBorderWrapper"] {border-radius:12px;}
    .hero {background:linear-gradient(110deg,#102d50,#087e91);color:white;padding:14px;border-radius:14px;margin-bottom:16px;}
    .tiles {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:10px 0;} .tile {background:#fff;border:1px solid #d5e2ee;border-left:4px solid #078398;border-radius:10px;padding:12px;overflow-wrap:anywhere;} .tile small {display:block;color:#52667a;font-size:12px;} .tile strong {display:block;color:#153b59;font-size:15px;margin-top:5px;} .hero h1 {color:white;font-size:27px;margin:0;} .hero {box-shadow:0 8px 22px #123d6022;padding:20px 24px;} .tile:nth-child(4n+1){background:#e8f0ff;border-left-color:#2563eb;} .tile:nth-child(4n+2){background:#fff1dc;border-left-color:#d97706;} .tile:nth-child(4n+3){background:#e1f5ef;border-left-color:#059669;} .tile:nth-child(4n+4){background:#f0eaff;border-left-color:#7c3aed;} .block-container{padding-top:2rem;max-width:1500px;} [data-testid="stVerticalBlockBorderWrapper"]{background:#ffffff;border-color:#d6e3ef;box-shadow:0 3px 12px #123d600d;} .sectionhead{background:linear-gradient(100deg,#123d60,#087e91);color:white;padding:10px 14px;border-radius:9px;font-weight:650;margin:8px 0;} [data-testid="stChatMessage"]{background:#edf5fc;border-radius:12px;}
    </style><div class="hero"><h1>Auto Repair Recommendation Engine</h1>Galileo · Meraca | Transaction intelligence &amp; operator guidance</div>""",unsafe_allow_html=True)
    st.caption("Read-only payment processing • Synthetic demonstration evidence • Operator review required")
    choice=st.sidebar.selectbox("Execution mode",["Auto Detect","Offline Basic","Offline Ollama","GCP Cloud Shell","GCP Cloud Run"])
    mode,detail=runtime({"Auto Detect":"auto","Offline Basic":"offline","Offline Ollama":"ollama","GCP Cloud Shell":"cloud","GCP Cloud Run":"cloud"}[choice])
    (st.sidebar.warning if mode=="Offline basic" and choice.startswith("GCP") else st.sidebar.success)(mode)
    st.sidebar.caption(detail)
    model=CONFIG["model"] if mode=="Cloud Vertex AI" else CONFIG["ollama_model"] if mode=="Local Ollama" else "None"
    if mode!="Offline basic": st.sidebar.caption("Model: "+model)
    if st.sidebar.button("Recheck AI connection"):
     from config import cloud_probe, project
     cloud_probe.cache_clear(); project.cache_clear(); st.rerun()
    with st.sidebar.expander("Feedback History"):
     import csv, io
     records=feedback_history()
     st.caption("Storage: "+str(feedback_path()))
     st.write(f"Accepted: {sum(r['decision']=='Accepted' for r in records)} | Rejected: {sum(r['decision']=='Rejected' for r in records)}")
     if records:
      st.dataframe(records)
      buf=io.StringIO(); writer=csv.DictWriter(buf,fieldnames=list(records[0])); writer.writeheader(); writer.writerows(records)
      st.download_button("Export feedback CSV",buf.getvalue(),"feedback.csv","text/csv")
     else: st.caption("No feedback recorded yet.")
    @st.cache_data(show_spinner=False)
    def history():
     pairs=load(); return pairs,load.issues
    pairs,issues=history()
    st.sidebar.markdown(f"**Historical pairs:** {len(pairs):,}")
    if issues: st.sidebar.warning(f"{len(issues)} ingestion issues — review health details")
    else: st.sidebar.success("Knowledge base: no ingestion issues reported")
    if st.sidebar.button("Refresh knowledge base"): st.cache_data.clear(); st.rerun()
    with st.sidebar.expander("Knowledge Base Health"): st.write(f"{len(issues)} ingestion issues"); st.write(issues or "No issues detected")
    st.sidebar.caption("Basic mode uses structured and lexical retrieval; LLM modes generate guidance and chat.")
    if st.sidebar.button("Clear current transaction"):
     for k in ("payment_raw","key","result","chat","show_rec"):
      st.session_state.pop(k,None)
     st.session_state["upload_generation"]=st.session_state.get("upload_generation",0)+1
    f=st.file_uploader("Current MeracaOut XML",type=["txt","xml"],key="payment_upload_"+str(st.session_state.get("upload_generation",0)))
    if f:
     st.session_state["payment_raw"]=f.getvalue()
    raw=st.session_state.get("payment_raw")
    if raw is None:
     st.info("Upload a current payment to begin.")
     st.stop()
    try:
     q=parse(raw)
     if (q["direction"]!="out" and not q["fields"].get("Txn/STPProcessed")) or not q["ref"] or not q["exception"]: raise ValueError("Current MeracaOut exception required")
    except Exception as e: st.error(str(e)); st.stop()
    key=hashlib.sha256(raw+mode.encode()).hexdigest()
    if st.session_state.get("key")!=key:
     st.session_state.pop("result",None); st.session_state["key"]=key; st.session_state["chat"]=[]; st.session_state["show_rec"]=True
    from html import escape
    def tile(label,value):
     return f'<div class="tile"><small>{escape(label)}</small><strong>{escape(str(value))}</strong></div>'
    st.markdown('<div class="tiles">'+''.join(tile(k,v) for k,v in [
     ("Payment reference",q["ref"]),("Exception",q["exception"]),("Failed field",", ".join(q["failed"]) or "Not present"),("Error codes",", ".join(q["codes"]) or "Not present"),
     ("Payment date",q["fields"].get("Txn/ValueDate","Not present")),("Message type",q["fields"].get("Txn/CableMsgType","Not present")),("Amount",q["fields"].get("Txn/Amount","Not present")),("Currency",q["fields"].get("Txn/CurrencyCode","Not present"))])+'</div>',unsafe_allow_html=True)
    with st.expander("Current transaction evidence"):
     st.dataframe(q["logs"],use_container_width=True)
     st.download_button("Download original XML",raw,file_name="current.xml")
    if st.button("Regenerate recommendation") or "result" not in st.session_state:
     try:
      st.session_state["result"]=recommend(q,pairs,mode)
     except Exception as e: st.error(str(e))
    if "result" not in st.session_state: st.stop()
    paths,hits,actions,notes=st.session_state["result"]
    for note in notes: st.warning(note)
    st.caption("Recommendation source: "+("Evidence templates" if mode=="Offline basic" or any(n.startswith("AI guidance unavailable") for n in notes) else mode+" — "+model))
    if st.button("Hide recommendations" if st.session_state.get("show_rec",True) else "Reopen recommendations"):
     st.session_state["show_rec"]=not st.session_state.get("show_rec",True)
     st.rerun()
    rec,chat=st.columns([3,2])
    with chat:
     st.markdown('<div class="sectionhead">Talk to your AI Agent</div>',unsafe_allow_html=True)
     st.caption("Transaction intelligence assistant — "+mode)
     for role,msg in st.session_state.get("chat",[]):
      with st.chat_message(role): st.write(msg)
     with st.form("ask_"+key,clear_on_submit=True):
      question=st.text_input("Talk to your AI Agent about this transaction")
      sent=st.form_submit_button("Send")
     if sent and question.strip():
      try:
       with st.spinner("Analyzing transaction evidence..."):
        reply=answer(q,paths,hits,actions,question,mode,st.session_state["chat"],model)
      except Exception as e:
       reply="LLM unavailable; offline evidence response:\n"+answer(q,paths,hits,actions,question,"Offline basic",[])
      st.session_state["chat"] += [("user",question),("assistant",reply)]
      with st.chat_message("user"): st.write(question)
      with st.chat_message("assistant"): st.write(reply)
    with rec:
     if not st.session_state.get("show_rec",True):
      st.info("Recommendations hidden. Use Reopen recommendations.")
     else:
      st.markdown('<div class="sectionhead">Recommended operator actions</div>',unsafe_allow_html=True)
      for i,x in enumerate(actions,1): st.write(f"{i}. {x}")
      with st.expander("Matching attributes and rationale"):
       st.write(", ".join(paths)); st.caption("Exact attribute overlap, not probability of repair success.")
      st.markdown('<div class="sectionhead">Similar historical cases</div>',unsafe_allow_html=True)
      st.caption(f"{len(hits):,} qualifying historical cases")
      page=st.number_input("Historical results page",min_value=1,max_value=max(1,(len(hits)+9)//10),step=1,key="page_"+key)
      for h in hits[(page-1)*10:page*10]:
       with st.container(border=True):
        st.write("Payment Reference:",h["before"]["ref"]); st.write(h["status"]); st.caption(h["before"]["source"])
        st.caption(h["before"]["file"]+" → "+h["after"]["file"])
        st.write("Attribute overlap:",f'{h["score"]:.0%}')
        st.write("Repair details:", " · ".join(l.get("Description","") for l in h["after"]["logs"] if l.get("Event") in ("ACCOUNT","OUTBOUND REPAIR","OUTBOUND APPROVE","OUTBOUND INVESTIGATION","DUPLICATE CHECK")) [:450] or "See audit evidence")
        with st.expander("Historical payment details and field changes"):
         st.write("Exception:",h["before"]["exception"]); st.write("Failed fields:",", ".join(h["before"]["failed"])); st.write("Error codes:",", ".join(h["before"]["codes"]))
         st.dataframe([{"Field":k,"Before":h["before"]["fields"].get(k,""),"After":h["after"]["fields"].get(k,"")} for k in sorted(h["before"]["fields"].keys()|h["after"]["fields"].keys())],use_container_width=True)
         st.dataframe(h["before"]["logs"])
        with st.expander("View audit evidence"):
         st.dataframe(h["after"]["logs"])
         st.download_button("Download historical XML",Path(h["after"]["path"]).read_bytes(),file_name=h["after"]["file"],key="xml_"+h["before"]["ref"]+h["before"]["source"])
      if not hits: st.info("No matching historical cases.")
      
      with st.expander("Prior operator feedback (not verified repair outcomes)"): st.write(feedback(q))
      with st.form("decision_"+key):
       reason=st.text_area("Operator decision reason")
       a,b=st.columns(2)
       accept=a.form_submit_button("Accept Guidance"); reject=b.form_submit_button("Reject")
       if accept or reject:
        try:
         rid,created=save(q,actions,hits,"Accepted" if accept else "Rejected",reason,mode,model)
         st.session_state["receipt_"+key]=f"Feedback #{rid} "+("recorded" if created else "already recorded")+". No payment modified."
        except (ValueError,sqlite3.Error) as e: st.error(str(e))
      if st.session_state.get("receipt_"+key): st.success(st.session_state["receipt_"+key])
      st.caption("Decisions and comments are saved for future retrieval. Payment repair remains manual.")

if __name__ == "__main__":
    main()
