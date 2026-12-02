import time
import streamlit as st
from google import genai

st.set_page_config(page_title="Refinery AI GRM Optimizer", page_icon="🛢️", layout="wide")
st.title("🛢️ Indian Refinery Crude Assay & AI GRM Optimizer")
st.write("Select an Indian refinery configuration, crude slate, and market prices to calculate GRM, Net Margin, and plant-specific operational insights.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

indian_refineries = {
    "Jamnagar Complex (Coastal Gujarat - Ultra-High NCI, Coker & Integrated Petchem)": "Coastal Gujarat, ultra-high complexity (NCI > 14), massive Delayed Cokers, hydrocrackers, and integrated petrochemical/aromatic units; handles heavy/high-TAN/high-sulfur crudes.",
    "Paradip Refinery (Coastal Odisha - High NCI, Coker & Petchem)": "East Coast port-based, high complexity (NCI ~12.2), Delayed Coker, INDMAX FCC, and PP/PX petchem integration; designed for heavy sour crudes.",
    "Panipat Refinery & Petchem Complex (Inland Haryana - High NCI & Cracker)": "Inland northern India (crude via Mundra-Panipat pipeline), high complexity with Hydrocracker, Coker, and Naphtha Cracker (PE/PP/MEG).",
    "Mathura Refinery (Inland Uttar Pradesh - High NCI & Hydrocracker)": "Inland northern India (crude via Salaya-Mathura pipeline), high complexity (~10.5+ NCI) with Hydrocracker, FCC, and strict environmental/SOx emission controls due to Taj Trapezium Zone proximity.",
    "Bathinda Refinery & Petchem Complex (Inland Punjab - High NCI & DFCU)": "Inland northern India (crude via Mundra-Bathinda pipeline), high complexity (NCI ~12.6) with Delayed Coker, FCC, and Dual-Feed Cracker (PE/PP).",
    "Mumbai Refinery - BPCL Mahul (Coastal Maharashtra - High NCI & Hydrocracker)": "West Coast port-based (Mahul, Mumbai), urban-constrained footprint, high complexity (~10.5 NCI) with Hydrocracker, CCR, and clean fuels (BS-VI) focus.",
    "Mumbai Refinery - HPCL Mahul (Coastal Maharashtra - High NCI & Lube/FCC)": "West Coast port-based (Mahul, Mumbai), modernized high-complexity configuration (~10+ NCI) with Residue Upgradation, FCC, and major Lube Oil Base Stock (LOBS) integration.",
    "Kochi Refinery (Coastal Kerala - High NCI & Petchem)": "West Coast port-based, high complexity (NCI ~10.8) with Delayed Coker, PFCCU, and Propylene Derivative Petrochemical Project (PDPP).",
    "Mangalore Refinery / MRPL (Coastal Karnataka - High NCI & Aromatic)": "West Coast port-based, complex configuration with Delayed Coker, Hydrocrackers, PFCCU, and Aromatic complex.",
    "Visakhapatnam Refinery (Coastal Andhra - Upgraded High NCI)": "East Coast port-based, modernized high-complexity configuration with Slurry Hydrocracking / Residue Upgradation.",
    "Koyali / Gujarat Refinery (Inland Gujarat - High NCI)": "Inland western India, high complexity with Hydrocracker, Delayed Coker, and LAB/petchem integration.",
    "Chennai / Manali Refinery - CPCL (Coastal Tamil Nadu - Medium NCI)": "East Coast port-based (North Chennai), medium complexity (~9.5 NCI) with Hydrocracker, FCC, and a small Propylene Recovery Unit (PRU) ONLY — NO steam cracker and NO PE/PP polymer plants.",
    "Nagapattinam / Cauvery Basin Refinery (Coastal Tamil Nadu - Expanding Complex)": "East Coast Tamil Nadu (Nagapattinam), undergoing major greenfield expansion into a 9 MMTPA modern complex refinery with Residue Upgradation and Polypropylene (PP) petchem integration.",
    "Assam Refineries - Numaligarh / NRL, Digboi, Guwahati & Bongaigaon (Inland Northeast)": "Inland Northeast India, traditionally processing sweet/waxy Assam crude (low sulfur, high pour point/wax) with Hydrocrackers/Delayed Cokers; NRL expanding via Paradip-Numaligarh imported crude pipeline.",
    "Bina Refinery (Inland Madhya Pradesh - High NCI)": "Inland central India (crude via Vadinar-Bina pipeline), high complexity (~11.5 NCI) with Delayed Coker and Hydrocracker.",
    "Barmer Refinery & Petchem Complex (Inland Rajasthan - High NCI & Petchem)": "Inland western India, designed for heavy/waxy Rajasthan crude + imported blend with Petchem Cracker integration.",
    "Other / Custom Indian Refinery": "Specify custom refinery details below."
}

crude_grades = {
    "Arab_Heavy_Sour": {"crude_cost_usd": 92.0, "yields": {"Diesel (HSD)": 0.40, "Petrol (MS)": 0.20, "ATF (Jet Fuel)": 0.09, "Naphtha": 0.08, "LPG": 0.05, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.13, "Fuel & Loss": 0.05}},
    "Integrated_Petchem_Complex_Slate": {"crude_cost_usd": 91.0, "yields": {"Diesel (HSD)": 0.39, "Petrol (MS)": 0.19, "ATF (Jet Fuel)": 0.08, "Naphtha": 0.02, "LPG": 0.02, "Petrochemicals (PE/PP)": 0.12, "Petcoke/FO": 0.12, "Fuel & Loss": 0.06}},
    "Brent_Light_Sweet": {"crude_cost_usd": 98.5, "yields": {"Diesel (HSD)": 0.44, "Petrol (MS)": 0.26, "ATF (Jet Fuel)": 0.12, "Naphtha": 0.07, "LPG": 0.05, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.02, "Fuel & Loss": 0.04}},
    "Arabian_Light": {"crude_cost_usd": 96.0, "yields": {"Diesel (HSD)": 0.37, "Petrol (MS)": 0.21, "ATF (Jet Fuel)": 0.13, "Naphtha": 0.13, "LPG": 0.06, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.05, "Fuel & Loss": 0.05}},
    "Russian_Urals_Medium_Sour": {"crude_cost_usd": 82.50, "yields": {"Diesel (HSD)": 0.42, "Petrol (MS)": 0.21, "ATF (Jet Fuel)": 0.10, "Naphtha": 0.08, "LPG": 0.05, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.09, "Fuel & Loss": 0.05}},
    "Basrah_Heavy_Iraq": {"crude_cost_usd": 88.00, "yields": {"Diesel (HSD)": 0.36, "Petrol (MS)": 0.18, "ATF (Jet Fuel)": 0.08, "Naphtha": 0.07, "LPG": 0.04, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.21, "Fuel & Loss": 0.06}},
    "Nigerian_Bonny_Light": {"crude_cost_usd": 99.50, "yields": {"Diesel (HSD)": 0.46, "Petrol (MS)": 0.27, "ATF (Jet Fuel)": 0.13, "Naphtha": 0.06, "LPG": 0.03, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.01, "Fuel & Loss": 0.04}},
    "Mumbai_High_Indian_Sweet": {"crude_cost_usd": 95.00, "yields": {"Diesel (HSD)": 0.43, "Petrol (MS)": 0.25, "ATF (Jet Fuel)": 0.11, "Naphtha": 0.09, "LPG": 0.05, "Petrochemicals (PE/PP)": 0.00, "Petcoke/FO": 0.03, "Fuel & Loss": 0.04}},
    "Custom_Miscellaneous_Crude": {"crude_cost_usd": 90.00, "yields": {"Diesel (HSD)": 0.38, "Petrol (MS)": 0.20, "ATF (Jet Fuel)": 0.09, "Naphtha": 0.03, "LPG": 0.03, "Petrochemicals (PE/PP)": 0.12, "Petcoke/FO": 0.10, "Fuel & Loss": 0.05}}
}


col1, col2 = st.columns(2)
with col1:
    selected_refinery = st.selectbox("Select Processing Refinery in India", list(indian_refineries.keys()))
    if selected_refinery == "Other / Custom Indian Refinery":
        refinery_context = st.text_input("Describe Custom Refinery (Location, NCI, Coker/Petchem units)", value="Inland Indian Refinery, 10.5 NCI with Hydrocracker")
        refinery_label = refinery_context
    else:
        refinery_label = selected_refinery
        refinery_context = indian_refineries[selected_refinery]

    crude_name = st.selectbox("Select Crude Grade / Configuration", list(crude_grades.keys()))
    default_cost = crude_grades[crude_name]["crude_cost_usd"]
    crude_price_usd = st.number_input("Landed Crude Cost ($ / bbl)", value=float(default_cost), step=0.5)

    display_crude_name = crude_name
    if crude_name == "Custom_Miscellaneous_Crude":
        display_crude_name = st.text_input("Enter Custom Crude Name / Grade (for AI Analysis)", value="Custom Integrated Petchem Crude")
        st.info("Enter Custom Product Yields (% by volume — total must equal 100%):")
        c1, c2 = st.columns(2)
        with c1:
            y_hsd = st.number_input("Diesel (HSD) Yield %", min_value=0.0, max_value=100.0, value=38.0, step=1.0)
            y_ms = st.number_input("Petrol (MS) Yield %", min_value=0.0, max_value=100.0, value=20.0, step=1.0)
            y_atf = st.number_input("ATF (Jet Fuel) Yield %", min_value=0.0, max_value=100.0, value=9.0, step=1.0)
            y_nap = st.number_input("Naphtha Yield %", min_value=0.0, max_value=100.0, value=3.0, step=1.0)
        with c2:
            y_lpg = st.number_input("LPG Yield %", min_value=0.0, max_value=100.0, value=3.0, step=1.0)
            y_petchem = st.number_input("Petrochemicals (PE/PP) Yield %", min_value=0.0, max_value=100.0, value=12.0, step=1.0)
            y_fo = st.number_input("Petcoke / FO Yield %", min_value=0.0, max_value=100.0, value=10.0, step=1.0)
            y_fl = st.number_input("Fuel & Loss %", min_value=0.0, max_value=100.0, value=5.0, step=1.0)

        total_yield_pct = y_hsd + y_ms + y_atf + y_nap + y_lpg + y_petchem + y_fo + y_fl
        if abs(total_yield_pct - 100.0) > 0.01:
            st.warning(f"⚠️ Current Yield Total = **{total_yield_pct:.1f}%** (Please adjust so total equals 100.0%)")

        active_yields = {"Diesel (HSD)": y_hsd / 100.0, "Petrol (MS)": y_ms / 100.0, "ATF (Jet Fuel)": y_atf / 100.0, "Naphtha": y_nap / 100.0, "LPG": y_lpg / 100.0, "Petrochemicals (PE/PP)": y_petchem / 100.0, "Petcoke/FO": y_fo / 100.0, "Fuel & Loss": y_fl / 100.0}
    else:
        active_yields = crude_grades[crude_name]["yields"]

    opex_usd = st.number_input("Refinery + Petchem OpEx ($ / bbl)", value=3.5, step=0.25)
    usd_to_inr = st.number_input("Exchange Rate (₹ per $)", value=94.5, step=0.1)
    diesel_price = st.number_input("Diesel (HSD) Gate Price (₹ / Litre)", value=70.5, step=0.5)
    petrol_price = st.number_input("Petrol (MS) Gate Price (₹ / Litre)", value=70.0, step=0.5)

    with st.expander("Adjust Secondary & Petrochemical Product Prices"):
        atf_price = st.number_input("ATF (Jet Fuel) Gate Price (₹ / Litre)", value=73.0, step=0.5)
        naphtha_price = st.number_input("Naphtha Gate Price (₹ / Litre)", value=53.0, step=0.5)
        lpg_price = st.number_input("LPG Gate Price (₹ / Litre equiv.)", value=35.8, step=0.5)
        petchem_price = st.number_input("Petrochemicals PE/PP (₹ / Litre equiv.)", value=110.0, step=1.0)
        petcoke_price = st.number_input("Petcoke / FO Gate Price (₹ / Litre)", value=42.0, step=0.5)

    run_btn = st.button("Calculate GRM & Ask AI Economist", type="primary")

with col2:
    if run_btn:
        LITRES_PER_BARREL = 159.0
        prices = {"Diesel (HSD)": diesel_price, "Petrol (MS)": petrol_price, "ATF (Jet Fuel)": atf_price, "Naphtha": naphtha_price, "LPG": lpg_price, "Petrochemicals (PE/PP)": petchem_price, "Petcoke/FO": petcoke_price, "Fuel & Loss": 0.00}
        crude_cost_inr = crude_price_usd * usd_to_inr
        total_revenue_inr = 0.0
        breakdown = []

        for product, yield_pct in active_yields.items():
            litres = LITRES_PER_BARREL * yield_pct
            rate = prices.get(product, 0.0)
            val = litres * rate
            total_revenue_inr += val
            breakdown.append(f"- **{product}**: {yield_pct*100:.1f}% ({litres:.1f} L) @ ₹{rate:.2f}/L = **₹{val:,.2f}**")

        grm_inr = total_revenue_inr - crude_cost_inr
        grm_usd = grm_inr / usd_to_inr
        net_margin_usd = grm_usd - opex_usd
        net_margin_inr = net_margin_usd * usd_to_inr

        st.subheader(f"Gross Refining Margin ({display_crude_name}): ₹{grm_inr:,.2f} / bbl (${grm_usd:.2f} / bbl)")
        st.success(f"**Net Refining Margin at {refinery_label.split(' (')[0]} (after \\${opex_usd:.2f}/bbl OpEx): ₹{net_margin_inr:,.2f} / bbl (\\${net_margin_usd:.2f} / bbl)**")
        st.markdown("\n".join(breakdown))

        prompt = f"""
        You are a senior Indian refinery & petrochemical LP economist.
        Processing Refinery: {refinery_label} | Configuration & Logistics: {refinery_context}
        Crude/Config: {display_crude_name} | Cost: ${crude_price_usd}/bbl | OpEx: ${opex_usd}/bbl | FX: ₹{usd_to_inr}/$
        Current Yields: Diesel {active_yields.get('Diesel (HSD)', 0)*100:.0f}%, Petrol {active_yields.get('Petrol (MS)', 0)*100:.0f}%, ATF {active_yields.get('ATF (Jet Fuel)', 0)*100:.0f}%, Naphtha {active_yields.get('Naphtha', 0)*100:.0f}%, LPG {active_yields.get('LPG', 0)*100:.0f}%, Petchem (PE/PP) {active_yields.get('Petrochemicals (PE/PP)', 0)*100:.0f}%, Petcoke/FO {active_yields.get('Petcoke/FO', 0)*100:.0f}%.
        Calculated GRM: ${grm_usd:.2f}/bbl | Net Refining Margin: ${net_margin_usd:.2f}/bbl.
        In 4 concise bullet points tailored specifically to {refinery_label.split(' (')[0]}, evaluate:
        1. Refinery-Crude Fit & Logistics: Hardware match and coastal vs. inland pipeline constraints.
        2. LP Yield Optimization Recommendation: Suggest specific yield shifts based on {refinery_label.split(' (')[0]}'s secondary units (e.g., routing Naphtha/LPG to a Cracker/DFCU for PE/PP polymers if 0%, or upgrading FO in a Delayed Coker) and estimate the exact +USD/bbl GRM uplift so the user can test those adjusted yields.
        3. Net Margin Attractiveness (${net_margin_usd:.2f}/bbl) and product evacuation.
        4. Specific metallurgy/corrosion watchouts (sulfidic, TAN/naphthenic acid, or hydrotreating load).
        "CAUTION: Only recommend PE/PP polymer yields if the refinery has a Cracker/DFCU and PE/PP units; otherwise, flag that the refinery lacks PE/PP polymer units and advise the user to set PE/PP yield to 0%."
        """

        
        with st.spinner(f"Consulting AI Economist for {refinery_label.split(' (')[0]}..."):
            for model_name in ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemma-4-31b-it"]:
                try:
                    ai_response = client.models.generate_content(model=model_name, contents=prompt)
                    clean_text = ai_response.text.replace("$\\rightarrow$", "→").replace("\\rightarrow", "→").replace("$", "\\$")
                    st.info(f"**AI Economist Notes for {refinery_label.split(' (')[0]} *(via {model_name})*:**\n\n{clean_text}")
                    break
                except Exception as e:
                    time.sleep(2)

st.divider()
st.caption("⚠️ **Disclaimer:** Simulated product yields, Trade/Import Parity gate prices, polymer realization equivalents, and OpEx figures are approximate benchmarks intended for educational purposes and preliminary estimation only.")
