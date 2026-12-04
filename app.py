import os
import sqlite3
import pandas as pd
import streamlit as st
from src.agent import build_auditor_agent

st.set_page_config(page_title="Autonomous Financial & Security Auditor", layout="wide")
st.title("Autonomous Financial & Security Receipt Auditor")
st.caption("Local-First Agentic Workflow | LangGraph + Ollama + Qdrant + SQLite")

os.makedirs("data/uploads", exist_ok=True)

with st.sidebar:
    st.header("Bank Ledger & Analytics")
    conn = sqlite3.connect("data/transactions.db")
    df = pd.read_sql_query("SELECT * FROM bank_ledger", conn)
    conn.close()
    
    st.dataframe(df, use_container_width=True)
    st.metric("Total Ledger Spend", f"${df['amount'].sum():.2f}")
    st.bar_chart(df.set_index("merchant")["amount"])

col1, col2 = st.columns([1, 1.3])

with col1:
    st.subheader("1. Upload Receipt Image")
    uploaded_file = st.file_uploader("Choose a receipt (JPG/PNG)", type=["jpg", "jpeg", "png"])
    
    if uploaded_file:
        file_path = os.path.join("data/uploads", uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.image(file_path, caption="Uploaded Receipt", use_container_width=True)

with col2:
    st.subheader("2. Autonomous Audit Execution")
    if uploaded_file and st.button("Run Security & Financial Audit", type="primary"):
        agent = build_auditor_agent()
        query = f"Audit the receipt located at: {file_path}"
        
        with st.status("Agent reasoning and calling tools...", expanded=True) as status:
            final_answer = ""
            for step in agent.stream({"messages": [("user", query)]}, stream_mode="values"):
                latest_msg = step["messages"][-1]
                
                if hasattr(latest_msg, "tool_calls") and latest_msg.tool_calls:
                    for tc in latest_msg.tool_calls:
                        st.write(f"**Calling Tool:** {tc['name']}")
                        st.json(tc["args"])
                elif latest_msg.type == "tool":
                    st.write(f"**Tool Output ({latest_msg.name}):**")
                    st.code(latest_msg.content)
                elif latest_msg.type == "ai" and latest_msg.content:
                    final_answer = latest_msg.content
                    
            status.update(label="Audit Complete!", state="complete", expanded=False)
            
        st.subheader("Final Audit Verdict")
        st.markdown(final_answer)
