"""A rest clock independent of workout forms and database connections."""
import math
import time
import streamlit as st


def _set_clock(seconds):
    st.session_state.rest_clock = (time.monotonic() + seconds, seconds)


@st.fragment(run_every=1)
def rest_timer():
    end, total = st.session_state.get("rest_clock", (0, 0))
    left = max(0, math.ceil(end - time.monotonic()))
    with st.container(border=True):
        st.markdown(f"**Rest timer**　 {left // 60:02d}:{left % 60:02d}")
        if total:
            st.progress(left / total)
            if not left:
                st.success("Rest complete. Continue when ready.")
        for col, seconds in zip(st.columns(4), (30, 60, 90, 0)):
            col.button(f"{seconds}s" if seconds else "Reset", key=f"clock_{seconds}",
                       on_click=_set_clock, args=(seconds,), width="stretch")
