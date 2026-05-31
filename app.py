import streamlit as st
import pandas as pd
import numpy as np
from update_data import get_clean_data

st.title("FEH Dashboard")

df_FEH = get_clean_data() # Load the data

st.dataframe(df_FEH.tail(10))
