"""Run with python -m streamlit run app.py."""
import streamlit as st
from starlette.routing import Route
from services.sessions import exchange

app = st.App("ironpulse_ui.py", routes=[
    Route("/iron-session", exchange, methods=["POST"])
])
