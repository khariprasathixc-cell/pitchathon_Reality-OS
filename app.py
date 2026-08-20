import streamlit as st
import io
from datetime import datetime
from data import seed_orders, Claim
from trust_store import TrustStore
from engine import Engine
from extractor import extract_claims_from_pdf

# Initialize session state
if "orders" not in st.session_state:
    st.session_state.orders = seed_orders()
if "trust_store" not in st.session_state:
    st.session_state.trust_store = TrustStore()
if "engine" not in st.session_state:
    st.session_state.engine = Engine(st.session_state.trust_store)
if "extracted_claims" not in st.session_state:
    st.session_state.extracted_claims = []
if "extraction_message" not in st.session_state:
    st.session_state.extraction_message = ""

st.set_page_config(page_title="RealityOS - Business Data Reconciliation", layout="wide")

st.title("🏭 RealityOS - Business Data Reconciliation")
st.markdown("*ACME Motors Pvt Ltd. - Adaptive Trust Learning System*")

# Sidebar: Source Trust Levels
st.sidebar.header("Source Trust Levels")

def get_all_sources_with_authority():
    sources = {}
    for order in st.session_state.orders:
        for claim in order.claims:
            if claim.source not in sources:
                sources[claim.source] = claim.base_authority
    
    # Apply learned adjustments
    authority_data = {}
    for source, base_auth in sources.items():
        effective = st.session_state.trust_store.get_effective_authority(source, base_auth)
        authority_data[source] = effective
    
    return authority_data

authority_data = get_all_sources_with_authority()
if authority_data:
    st.sidebar.bar_chart(authority_data)
else:
    st.sidebar.write("No sources available yet")

st.sidebar.markdown("---")
st.sidebar.markdown("**How it works:**")
st.sidebar.markdown("- Upload documents to extract claims")
st.sidebar.markdown("- Confirm correct sources to build trust")
st.sidebar.markdown("- Trust levels adapt over time")

# Main content
st.header("Order Reconciliation Dashboard")

# Process all orders and compute results
all_results = []
for order in st.session_state.orders:
    conflicts = st.session_state.engine.detect_conflicts(order)
    fulfillment_risk = st.session_state.engine.check_fulfillment_risk(order)
    risk_level = st.session_state.engine.compute_order_risk(conflicts, fulfillment_risk)
    
    all_results.append({
        "order": order,
        "conflicts": conflicts,
        "fulfillment_risk": fulfillment_risk,
        "risk_level": risk_level
    })

# Operational health score
health_score = st.session_state.engine.operational_health_score(all_results)
st.metric("Operational Health Score", f"{health_score:.1f}/100")

# Order list
for result in all_results:
    order = result["order"]
    conflicts = result["conflicts"]
    fulfillment_risk = result["fulfillment_risk"]
    risk_level = result["risk_level"]
    
    # Color coding based on risk
    risk_colors = {
        "Critical": "🔴",
        "High": "🟠", 
        "Medium": "🟡",
        "Low": "🟢",
        "Normal": "🔵"
    }
    risk_emoji = risk_colors.get(risk_level, "⚪")
    
    with st.expander(f"{risk_emoji} {order.order_id} - Risk: {risk_level}"):
        st.subheader(f"Order {order.order_id}")
        
        # Fulfillment risk
        if fulfillment_risk["risk"] == "critical":
            st.error(fulfillment_risk["message"])
        else:
            st.success(fulfillment_risk["message"])
        
        # Conflicts
        if conflicts:
            st.subheader("Detected Conflicts")
            for i, conflict in enumerate(conflicts):
                st.markdown(f"**{conflict['field'].upper()} Conflict**")
                st.info(conflict['verdict'])
                
                # Evidence table
                st.markdown("**Evidence:**")
                for evidence in conflict['evidence']:
                    winner_mark = "✅ " if evidence == conflict['winner'] else ""
                    st.markdown(f"{winner_mark}- {evidence['source']}: {evidence['value']} (weight: {evidence['weight']:.2f})")
                
                st.markdown(f"**Confidence:** {conflict['confidence']:.1%}")
                
                # Confirm buttons
                st.markdown("**Confirm correct source:**")
                col1, col2, col3 = st.columns(3)
                
                unique_sources = list(set(e['source'] for e in conflict['evidence']))
                for idx, source in enumerate(unique_sources):
                    if idx < 3:
                        with [col1, col2, col3][idx]:
                            if st.button(f"Confirm {source}", key=f"{order.order_id}_{conflict['field']}_{source}"):
                                st.session_state.trust_store.record_outcome(source, True)
                                # Mark other sources as incorrect
                                for other_source in unique_sources:
                                    if other_source != source:
                                        st.session_state.trust_store.record_outcome(other_source, False)
                                st.rerun()
                    else:
                        if st.button(f"Confirm {source}", key=f"{order.order_id}_{conflict['field']}_{source}"):
                            st.session_state.trust_store.record_outcome(source, True)
                            for other_source in unique_sources:
                                if other_source != source:
                                    st.session_state.trust_store.record_outcome(other_source, False)
                            st.rerun()
                
                st.markdown("---")
        else:
            st.success("✅ No conflicts detected - all sources agree")
        
        st.markdown("---")

# Document Upload Section
st.header("📄 Upload New Document")
st.markdown("Upload a PDF to extract claims and add them to an existing order.")

uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file is not None:
    pdf_bytes = uploaded_file.read()
    claims, message = extract_claims_from_pdf(pdf_bytes)
    
    st.session_state.extracted_claims = claims
    st.session_state.extraction_message = message
    
    if message:
        if "Successfully" in message:
            st.success(message)
        else:
            st.warning(message)
    
    if claims:
        st.subheader("Extracted Claims")
        for claim in claims:
            st.markdown(f"- **{claim.field}**: {claim.value} (from {claim.source})")
        
        # Order selection
        st.subheader("Add to Order")
        order_options = [order.order_id for order in st.session_state.orders]
        selected_order = st.selectbox("Select order to add claims to", order_options)
        
        if st.button("Add Claims to Order"):
            # Add claims to selected order
            for order in st.session_state.orders:
                if order.order_id == selected_order:
                    for claim in claims:
                        order.claims.append(claim)
                    break
            
            st.success(f"Added {len(claims)} claim(s) to {selected_order}")
            st.session_state.extracted_claims = []
            st.session_state.extraction_message = ""
            st.rerun()

# Sample documents info
st.markdown("---")
st.header("📁 Sample Documents")
st.markdown("Sample PDFs are available in the `/sample_docs` folder:")
st.markdown("- `customer_email_ord1024.pdf` - Customer email with quantity: 1200")
st.markdown("- `supplier_po_ord1042.pdf` - Supplier PO with delivery date: 2026-08-28")
