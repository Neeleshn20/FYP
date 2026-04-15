import streamlit as st

def render_degradation_report(detection_result):

    st.markdown("## Degradation Detection")

    if detection_result["severity"] == "CRITICAL":
        st.error("Severe system degradation detected.")

    elif detection_result["severity"] == "DEGRADED":
        st.warning("Moderate degradation observed.")

    else:
        st.success("System stable.")

    if detection_result["silent"]:
        st.warning(
            "⚠ Silent degradation detected — system appears stable but internal instability is rising."
        )

    st.markdown("### Key Changes")

    st.write(f"Risk Change: {detection_result['risk_change']:.3f}")
    st.write(f"Service Change: {detection_result['service_change']:.4f}")
    st.write(f"Loss Change: {detection_result['loss_change']:.4f}")