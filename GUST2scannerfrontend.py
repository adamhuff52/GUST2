import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="QC High-Speed Scanner", layout="centered")

# --- AUTO-FOCUS HACK ---
# This keeps the cursor in the input box so you never have to touch the mouse.
st.components.v1.html(
    """
    <script>
    var input = window.parent.document.querySelector('input[data-testid="stTextInput"]');
    input.focus();
    window.parent.document.addEventListener('click', function(e) {
        input.focus();
    });
    </script>
    """,
    height=0,
)

# Initialize Session States
if "active_tech" not in st.session_state:
    st.session_state.active_tech = None
if "current_pallet" not in st.session_state:
    st.session_state.current_pallet = []
if "all_data" not in st.session_state:
    st.session_state.all_data = pd.DataFrame(columns=["TECH", "SI#", "SERVICE", "COUNT"])

st.title("📦 Warehouse Scanner")

# The Universal Input Box
scan_val = st.text_input("Ready for scan...", key="barcode_scanner").strip()

if scan_val:
    # --- BADGE SCAN (4 Digits) ---
    if len(scan_val) == 4:
        # 1. If there's an existing pallet, "ship" it to the master list first
        if st.session_state.current_pallet:
            new_rows = []
            for i, tag in enumerate(st.session_state.current_pallet):
                new_rows.append({
                    "TECH": st.session_state.active_tech if i == 0 else "", # Only first row gets Tech ID
                    "SI#": "BM3R49", # Placeholder SI# as per your example
                    "SERVICE": tag,
                    "COUNT": i + 1
                })
            
            # Append to master history
            st.session_state.all_data = pd.concat([st.session_state.all_data, pd.DataFrame(new_rows)], ignore_index=True)
            st.toast(f"Pallet for {st.session_state.active_tech} saved!", icon="💾")

        # 2. Start new pallet with the new badge
        st.session_state.active_tech = scan_val
        st.session_state.current_pallet = []
        st.success(f"New Pallet Started: Tech {scan_val}")

    # --- SERVICE TAG SCAN (7 Digits) ---
    elif len(scan_val) == 7:
        if st.session_state.active_tech:
            if scan_val not in st.session_state.current_pallet:
                st.session_state.current_pallet.append(scan_val)
                st.toast(f"Tag {scan_val} added", icon="✅")
            else:
                st.warning(f"Duplicate Tag: {scan_val}")
        else:
            st.error("❌ Scan Badge to Start!")

    # Clear and reset focus
    st.rerun()

# --- UI DISPLAY ---
col1, col2 = st.columns(2)
with col1:
    if st.session_state.active_tech:
        st.metric("Current Tech", st.session_state.active_tech)
with col2:
    st.metric("Pallet Count", len(st.session_state.current_pallet))

if st.session_state.current_pallet:
    st.write("### Current Pallet Items")
    st.write(st.session_state.current_pallet[::-1]) # Show newest on top

# --- EXPORT SECTION ---
if not st.session_state.all_data.empty:
    st.divider()
    st.subheader("Session History (GUST Format)")
    st.dataframe(st.session_state.all_data, use_container_width=True)
    
    csv = st.session_state.all_data.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download CSV for GUST",
        data=csv,
        file_name=f"qc_export_{datetime.now().strftime('%H%M')}.csv",
        mime="text/csv",
    )