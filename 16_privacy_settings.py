# 16_privacy_settings.py
import streamlit as st, json
st.title("🔒 Privacy & Confidentiality")
st.write("Demo: Data stored locally in JSON files. For production use secure DB and consent.")
if st.button("Clear demo data"):
    open("family_data.json","w").write("{}")
    open("users.json","w").write("{}")
    open("usage.json","w").write("{}")
    st.success("Cleared demo data.")
st.write("Consent checkbox is shown in sidebar during first use.")