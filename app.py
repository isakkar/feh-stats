import streamlit as st
import pandas as pd
import numpy as np

st.title("My First Free Dashboard")
st.write("Move the slider to watch the chart update dynamically.")

# Add an interactive slider widget
num_points = st.slider("Select number of data points", min_value=10, max_value=500, value=100)

# Generate dummy data based on the slider input
data = pd.DataFrame(
    np.random.randn(num_points, 2),
    columns=['X-Axis', 'Y-Axis']
)

# Render a native line chart
st.line_chart(data)