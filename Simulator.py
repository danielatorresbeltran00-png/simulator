import streamlit as st
import plotly.graph_objects as go
import pandas as pd

# -----------------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------------
st.set_page_config(
    page_title="Regenerative Factory Simulator",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# 2. SYSTEM LOGIC FUNCTIONS
# -----------------------------------------
def limit_value(value, minimum=0.0, maximum=100.0):
    """Keeps variables within a logical percentage range."""
    return max(minimum, min(value, maximum))

def calculate_ecosystem(prod, cap_carb, water_filt, waste_mgt, soil_reg, energy_eff, res_use):
    """
    Calculates output variables based on user inputs.
    Includes trade-offs between industrial production and regenerative measures.
    """
    # 1. Pollution Level (Increases with production/resources, decreases with mitigation)
    industrial_pressure = (prod * 0.7) + (res_use * 0.5)
    mitigation = (waste_mgt * 0.5) + (energy_eff * 0.3)
    pollution = limit_value(industrial_pressure - mitigation)
    
    # 2. Water Quality (Depends on filtration and is penalized by pollution)
    water_quality = limit_value(100 - (pollution * 0.4) + (water_filt * 0.6))
    
    # 3. Nutrient Cycle (Edafology: improves with regeneration, drops with toxic waste)
    nutrient_cycle = limit_value(20 + (soil_reg * 0.7) + (waste_mgt * 0.2) - (pollution * 0.3))
    
    # 4. Biodiversity (Composite indicator)
    biodiversity = limit_value((water_quality * 0.35) + (nutrient_cycle * 0.35) - (pollution * 0.4) + 20)
    
    # 5. Local Temperature (Simplified atmospheric dynamics: °C anomaly)
    # Base temp of 25°C. Increases with production, drops with carbon capture.
    local_temp = 25.0 + (prod * 0.04) - (cap_carb * 0.05) - (energy_eff * 0.01)
    
    # 6. Ecosystem Health (Overall average of natural state)
    ecosystem_health = limit_value((biodiversity + water_quality + nutrient_cycle + (100 - pollution)) / 4)
    
    # 7. Overall Sustainability (Balance between operating the factory and maintaining the environment)
    sustainability = limit_value((ecosystem_health * 0.7) + (energy_eff * 0.3))
    
    return {
        "pollution": pollution,
        "water_quality": water_quality,
        "nutrient_cycle": nutrient_cycle,
        "biodiversity": biodiversity,
        "local_temp": local_temp,
        "ecosystem_health": ecosystem_health,
        "sustainability": sustainability
    }

def determine_status(health):
    """Classifies the system's state based on ecosystem health."""
    if health < 40:
        return "Degraded System", "red", "🚨"
    elif health < 75:
        return "Balanced Operation", "orange", "⚖️"
    else:
        return "Regenerative System", "green", "🌿"

def colorize_metric(value, inverse=False):
    """Returns a Streamlit color string based on the value's health."""
    if inverse:  # For metrics where lower is better (e.g., Pollution)
        if value <= 30: return "green"
        elif value <= 70: return "orange"
        else: return "red"
    else:  # For metrics where higher is better (e.g., Biodiversity)
        if value >= 75: return "green"
        elif value >= 40: return "orange"
        else: return "red"

def colorize_temp(temp):
    """Specific color logic for temperature."""
    if temp > 28.0: return "red"
    elif temp > 26.0: return "orange"
    elif temp < 24.0: return "orange" # Too cold due to over-capture
    else: return "green"

# -----------------------------------------
# 3. PRESETS DEFINITION
# -----------------------------------------
PRESETS = {
    "Aggressive Production": {"prod": 130, "res": 90, "eff": 20, "carb": 10, "filt": 10, "waste": 20, "soil": 5},
    "Balanced Operation": {"prod": 80, "res": 60, "eff": 60, "carb": 50, "filt": 60, "waste": 70, "soil": 40},
    "Regenerative Mode": {"prod": 50, "res": 30, "eff": 90, "carb": 85, "filt": 90, "waste": 95, "soil": 90}
}

# -----------------------------------------
# 4. USER INTERFACE (SIDEBAR - INPUTS)
# -----------------------------------------
st.sidebar.title("🎛️ Control Panel")
st.sidebar.markdown("Modify operational parameters or select a preset.")

# Preset Selector
selected_mode = st.sidebar.selectbox(
    "⚙️ Select Operation Mode", 
    ["Custom", "Aggressive Production", "Balanced Operation", "Regenerative Mode"]
)

# Determine if sliders should be disabled
is_preset = selected_mode != "Custom"
# Fetch default values based on preset, or use base defaults for Custom
defaults = PRESETS.get(selected_mode, {"prod": 80, "res": 60, "eff": 40, "carb": 20, "filt": 30, "waste": 40, "soil": 10})

st.sidebar.subheader("🏭 Industrial Variables")
production = st.sidebar.slider("Production Level", 0, 150, defaults["prod"], disabled=is_preset)
res_use = st.sidebar.slider("Natural Resources Use", 0, 100, defaults["res"], disabled=is_preset)
energy_eff = st.sidebar.slider("Energy Efficiency", 0, 100, defaults["eff"], disabled=is_preset)

st.sidebar.subheader("🌱 Regenerative Measures")
carbon_cap = st.sidebar.slider("Carbon Capture", 0, 100, defaults["carb"], disabled=is_preset)
water_filt = st.sidebar.slider("Water Filtration", 0, 100, defaults["filt"], disabled=is_preset)
waste_mgt = st.sidebar.slider("Waste Management", 0, 100, defaults["waste"], disabled=is_preset)
soil_reg = st.sidebar.slider("Soil Regeneration", 0, 100, defaults["soil"], disabled=is_preset)

# -----------------------------------------
# 5. CALCULATIONS
# -----------------------------------------
results = calculate_ecosystem(
    production, carbon_cap, water_filt, 
    waste_mgt, soil_reg, energy_eff, res_use
)

status_text, color, icon = determine_status(results["ecosystem_health"])

# -----------------------------------------
# 6. MAIN DASHBOARD (OUTPUTS)
# -----------------------------------------
st.title("🌿 Regenerative Factory Simulator")
st.markdown("Explore how operational decisions transform the industry: from a source of degradation to an engine of ecological regeneration.")

# --- General Status Panel ---
st.subheader("Current Ecosystem Status")
if color == "red":
    st.error(f"{icon} **{status_text}**: Industrial pressure has exceeded the carrying capacity of the environment.")
elif color == "orange":
    st.warning(f"{icon} **{status_text}**: Impacts are being mitigated, but the ecosystem is not actively improving.")
else:
    st.success(f"{icon} **{status_text}**: The factory is returning more ecological value than it extracts.")

st.divider()

# --- Main KPIs ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Ecosystem Health", f"{results['ecosystem_health']:.1f}%")
col2.metric("Overall Sustainability", f"{results['sustainability']:.1f}%")
col3.metric("Pollution Level", f"{results['pollution']:.1f}%", delta_color="inverse")
col4.metric("Est. Local Temp.", f"{results['local_temp']:.1f} °C")

st.divider()

# --- Visual Charts ---
col_graf1, col_graf2 = st.columns((1.2, 1))

with col_graf1:
    st.markdown("### Environmental Balance")
    categories = ['Biodiversity', 'Water Quality', 'Nutrient Cycle', 'Sustainability', 'Pollution Control']
    values = [
        results['biodiversity'], 
        results['water_quality'], 
        results['nutrient_cycle'], 
        results['sustainability'], 
        100 - results['pollution'] 
    ]
    
    fig_radar = go.Figure(data=go.Scatterpolar(
        r=values + [values[0]], 
        theta=categories + [categories[0]],
        fill='toself',
        line_color='#2ECC71' if color == "green" else ('#F39C12' if color == "orange" else '#E74C3C')
    ))
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        margin=dict(l=40, r=40, t=20, b=20)
    )
    st.plotly_chart(fig_radar, width='stretch')

with col_graf2:
    st.markdown("### Indicator Breakdown")
    df_indicators = pd.DataFrame({
        "Indicator": ["Biodiversity", "Water Quality", "Nutrient Cycle", "Pollution Level"],
        "Value": [results['biodiversity'], results['water_quality'], results['nutrient_cycle'], results['pollution']]
    })
    
    fig_bar = go.Figure(go.Bar(
        x=df_indicators['Value'],
        y=df_indicators['Indicator'],
        orientation='h',
        marker_color=['#27AE60', '#3498DB', '#8E44AD', '#E74C3C']
    ))
    fig_bar.update_layout(
        xaxis=dict(range=[0, 100]),
        margin=dict(l=0, r=0, t=20, b=20)
    )
    st.plotly_chart(fig_bar, width='stretch')

# -----------------------------------------
# 7. HOW TO READ THE MODEL
# -----------------------------------------
st.divider()
with st.expander("📖 How to Read the Model & Indicators Details", expanded=False):
    st.markdown("""
    ### Understanding the Simulation
    This model utilizes a simplified mass and energy balance to visualize the trade-offs between industrial output and ecological stability. The radar chart (spider web) shows the harmony of the system: a large, symmetrical shape indicates a robust, regenerative operation, while a collapsed shape warns of environmental degradation.
    
    ### Output Indicators Explained
    """)
    
    # Formatting outputs with dynamic colors based on their current value
    col_ind1, col_ind2 = st.columns(2)
    
    with col_ind1:
        st.markdown(f"**Ecosystem Health** :{colorize_metric(results['ecosystem_health'])}[{results['ecosystem_health']:.1f}%]")
        st.caption("An aggregate index of the biological and physical integrity of the environment. Measured as a weighted average of water, soil, and biological metrics.")
        
        st.markdown(f"**Biodiversity** :{colorize_metric(results['biodiversity'])}[{results['biodiversity']:.1f}%]")
        st.caption("Represents flora and fauna stability. It drops sharply if pollution exceeds the mitigation capacity of the ecosystem.")

        st.markdown(f"**Nutrient Cycle** :{colorize_metric(results['nutrient_cycle'])}[{results['nutrient_cycle']:.1f}%]")
        st.caption("Rooted in edafology principles, this measures soil health and its ability to process organic matter. Highly dependent on *Soil Regeneration* and hindered by toxic waste.")
        
    with col_ind2:
        st.markdown(f"**Pollution Level** :{colorize_metric(results['pollution'], inverse=True)}[{results['pollution']:.1f}%]")
        st.caption("The amount of untreated physical and chemical waste released. Measured as the net difference between industrial pressure and active mitigation efforts.")

        st.markdown(f"**Local Temperature** :{colorize_temp(results['local_temp'])}[{results['local_temp']:.1f} °C]")
        st.caption("Follows basic thermodynamics and atmospheric dynamics. It models the local micro-climate heat anomaly driven by industrial emissions, mitigated by *Carbon Capture*.")

        st.markdown(f"**Water Quality** :{colorize_metric(results['water_quality'])}[{results['water_quality']:.1f}%]")
        st.caption("Indicates the purity of local water bodies. Measured by offsetting baseline pollution with the factory's internal *Water Filtration* systems.")