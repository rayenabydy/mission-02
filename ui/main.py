import os

import requests
import streamlit as st

st.title("Mission Control - Support IT")
text = st.text_area("Incident fictif", max_chars=500)
if st.button("Classifier"):
    try:
        url = os.getenv("API_URL", "http://api:8000")
        response = requests.post(url + "/classify",
                                 json={"description": text}, timeout=5)
        response.raise_for_status()
        st.json(response.json())
    except requests.RequestException:
        st.error("API inaccessible ou entree invalide.")
