"""Streamlit entry point for the CareBridge AI demonstration."""

from pathlib import Path
import uuid

from dotenv import load_dotenv
import streamlit as st

from carebridge.database import HospitalDatabase
from carebridge.gemini import GeminiResponder
from carebridge.service import CareBridgeService
from carebridge.workflow import ChatWorkflow

load_dotenv()
st.set_page_config(page_title="CareBridge AI", page_icon="🏥", layout="wide")


@st.cache_resource
def resources():
    db = HospitalDatabase(Path(__file__).with_name("carebridge.db"))
    service = CareBridgeService(GeminiResponder())
    return db, service, ChatWorkflow(db, service)


db, service, workflow = resources()
for key, default in {"conversation_id": uuid.uuid4().hex, "messages": [], "pending": None}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.title("CareBridge AI")
st.caption("Synthetic educational prototype — not a medical device or emergency service")

with st.sidebar:
    role_label = st.radio("I am a", ("Patient", "Doctor", "Hospital staff"))
    role = {"Patient": "patient", "Doctor": "doctor", "Hospital staff": "staff"}[role_label]
    defaults = {"patient": "Demo Patient A", "doctor": "Dr. Lim", "staff": "Demo Nurse A"}
    alias = st.text_input("Synthetic user alias", value=defaults[role])
    st.info("Call 999 for emergencies. Do not enter real personal, medical, or hospital information.")
    if service.responder.enabled:
        st.info("Gemini key found in .env. Use the live test below to verify project access.")
        if st.button("Test Gemini API now"):
            with st.spinner("Sending a minimal test request..."):
                st.session_state.api_diagnostic = service.responder.diagnose()
        if "api_diagnostic" in st.session_state:
            diagnostic = st.session_state.api_diagnostic
            (st.success if diagnostic["ok"] else st.error)(diagnostic["message"])
    else:
        st.info("Offline retrieval mode (no Gemini key configured).")
    if st.button("New conversation"):
        st.session_state.conversation_id = uuid.uuid4().hex
        st.session_state.messages = []
        st.session_state.pending = None
        st.rerun()

chat_tab, records_tab, about_tab = st.tabs(("Natural-language assistant", "Database records", "About"))

with chat_tab:
    st.subheader(f"{role_label} assistant")
    st.write("Try: ‘Book a Cardiology appointment’, ‘Show my appointments’, ‘Reschedule APT-…’, or ‘The ward printer is not working’. ")
    for item in st.session_state.messages:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    if prompt := st.chat_input("Describe what you need in ordinary language"):
        if not alias.strip():
            st.error("Enter a synthetic user alias in the sidebar first.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            try:
                result = workflow.handle(prompt, role, alias, st.session_state.conversation_id, st.session_state.pending)
                st.session_state.pending = result["pending"]
                answer = result["answer"]
            except ValueError as exc:
                answer = f"I could not complete that action: {exc}"
            with st.chat_message("assistant"):
                st.markdown(answer)
                if service.last_generation_error:
                    st.caption("Gemini was unavailable; this answer used approved offline retrieval.")
            st.session_state.messages.append({"role": "assistant", "content": answer})

with records_tab:
    st.subheader("SQLite audit and transaction records")
    st.caption("This view proves chat actions are persisted. All entries must remain synthetic.")
    if st.button("Refresh records"):
        st.rerun()
    st.markdown("#### Appointments")
    st.dataframe(db.recent_appointments(), width="stretch")
    st.markdown("#### IT tickets")
    st.dataframe(db.recent_tickets(), width="stretch")
    st.markdown("#### Action log")
    st.dataframe(db.recent_actions(), width="stretch")
    st.markdown("#### Current conversation transcript")
    st.dataframe(db.recent_messages(st.session_state.conversation_id), width="stretch")

with about_tab:
    st.markdown(
        """
        ### Prototype boundaries
        CareBridge supports synthetic appointment booking, rescheduling and cancellation; doctor schedule
        lookup; patient service questions; and internal IT troubleshooting/ticket creation. Every chat message
        and confirmed action is stored in local SQLite for demonstration and evaluation.

        Gemini 3.5 Flash-Lite is optional and only phrases answers grounded in the approved fictional
        knowledge base. Database changes use deterministic Python workflows with explicit confirmation.
        The system does not diagnose illness, recommend treatment, access real health records, or replace staff.
        """
    )
