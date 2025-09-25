import streamlit as st, os, json

BASE_DIR = os.path.dirname(__file__)
VALID_FILE = "valid_icd10_epilepsy.json"
MB_FILE = "epilepsy_mb.json"

with open(os.path.join(BASE_DIR, VALID_FILE)) as f:
    VALID = [c.upper() for c in json.load(f)["valid_icd10"]]
with open(os.path.join(BASE_DIR, MB_FILE)) as f:
    MB = json.load(f)

st.set_page_config(page_title="Epilepsy MB", layout="centered")
st.markdown("### Epilepsy MB\nA styled, flexible input basket checker.")

with st.form("main_form"):
    st.markdown("**Enter request**")
    icd = st.text_input('Submitted ICD-10 code', placeholder='').strip().upper()
    med = st.text_input('Requested medicine code', placeholder='').strip().upper()
    qty = st.number_input('Requested quantity', min_value=0, value=1)
    loaded = st.checkbox('Is Epilepsy MB already loaded?')
    submitted = st.form_submit_button('Check request')

if submitted:
    reasons = []
    icd_ok = icd in VALID
    if icd_ok:
        icd_msg = "ICD-10 code is in the accepted list."
    else:
        icd_msg = "ICD-10 code is NOT in the accepted list."
        reasons.append(icd_msg)

    med_codes = [m["code"].upper() for m in MB["medicines"]]
    if med in med_codes:
        med_msg = "Medicine code matches an item in the basket."
        max_map = {m["code"].upper(): m["max_qty"] for m in MB["medicines"]}
        max_allowed = max_map.get(med, None)
        if max_allowed is None:
            qty_msg = "No quantity limit found for this medicine."
        elif qty <= max_allowed:
            qty_msg = f"Quantity entered ({qty}) is within the maximum allowed ({max_allowed})."
        else:
            qty_msg = f"Quantity entered ({qty}) EXCEEDS the maximum allowed ({max_allowed})."
            reasons.append(qty_msg)
    else:
        med_msg = "Medicine code NOT found in basket."
        reasons.append(med_msg)
        max_allowed = None
        qty_msg = ""

    if icd_ok and (med in med_codes) and (max_allowed is not None and qty <= max_allowed):
        if not loaded:
            st.success("Action: trigger_creation — ICD valid, medicine in basket, quantity OK.")
        else:
            st.success("Action: proceed_to_authorization — basket already loaded; ready for authorization.")
    else:
        st.error("Action: manual_intervention — see details below.")

    with st.expander("Details of validation"):
        st.write(icd_msg)
        st.write(med_msg)
        if qty_msg:
            st.write(qty_msg)
        if reasons:
            st.write("Notes:")
            for r in reasons:
                st.write("- " + r)
