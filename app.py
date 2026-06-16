import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from update_data import get_clean_data

st.set_page_config(layout="wide")
st.title("FEH Dashboard")

df_FEH = get_clean_data() # Load the data

# st.dataframe(df_FEH.tail(10))

cont_1 = st.container(border=True)
col_1_1, col_1_2 = cont_1.columns(2)

col_1_1.write("Characters with the most alts")
names_count = df_FEH['Name'].value_counts()
col_1_1.dataframe(names_count)

fig_alts = go.Figure(
    data=[go.Bar(x=names_count.index,y=names_count.head(20))],
    layout_title_text="Title"
)
fig_alts.update_xaxes(tickangle=60)
col_1_2.plotly_chart(fig_alts)

cont_2 = st.container(border=True)

main_titles_count = df_FEH['Title'].value_counts()
fig_titles = px.bar(main_titles_count, x=main_titles_count.index, y=main_titles_count.values, labels={'y': 'Number of heroes'})
cont_2.plotly_chart(fig_titles)

cont_3 = st.container(border=True)

main_titles_year_count = df_FEH.groupby('Year')['Title'].value_counts()
# Convert the MultiIndex Series to a DataFrame
main_titles_year_df = main_titles_year_count.reset_index(name='Count')
# Titles not in this list will appear at the end, in their default order.
custom_title_order = [
    'Heroes',
    'Engage',
    'Three Houses',
    'Awakening',
    'Fates',
    'Echoes',
    'Shadow Dragon / (New) Mystery',
    'The Blazing Blade',
    'The Binding Blade',
    'The Sacred Stones',
    'Radiant Dawn',
    'Path of Radiance',
    'Genealogy of the Holy War',
    'Thracia 776',
    'Tokyo Mirage Sessions ♯FE Encore'
]
# Convert 'Title' column to a categorical type with the specified custom order
# This will ensure the plotting order respects the list
main_titles_year_df['Title'] = pd.Categorical(main_titles_year_df['Title'], categories=custom_title_order, ordered=True)
# Define a color map for specific titles
# You can extend this dictionary to include all your desired titles and their colors
custom_color_map = {
    'Fates': 'blue',
    'Awakening': 'purple',
    'Shadow Dragon / (New) Mystery': 'navy',
    'The Blazing Blade': 'magenta',
    'Echoes': 'gray',
    'The Binding Blade': 'navajowhite',
    'Genealogy of the Holy War': 'cyan',
    'Path of Radiance': 'darksalmon',
    'The Sacred Stones': 'yellowgreen',
    'Heroes': 'red',
    'Thracia 776': 'pink',
    'Three Houses': 'green',
    'Tokyo Mirage Sessions ♯FE Encore': 'yellow',
    'Engage': 'orange',
    'Radiant Dawn': 'brown'
}
# Create a grouped bar chart with custom colors
fig_heroes_per_title = px.bar(main_titles_year_df, x='Year', y='Count', color='Title', barmode='group',
             title='Number of Heroes per Title by Year',
             labels={'Count': 'Number of Heroes', 'Title': 'Game Title'},
             color_discrete_map=custom_color_map)
fig_heroes_per_title.update_layout(xaxis_title='Release Year', yaxis_title='Number of Heroes')
cont_3.plotly_chart(fig_heroes_per_title)

cont_4 = st.container(border=True)

main_titles_book_count = df_FEH.groupby('Book')['Title'].value_counts()
# Graph of game representation per book
main_titles_book_df = main_titles_book_count.reset_index(name='Count')
custom_title_order = [
    'Heroes',
    'Engage',
    'Three Houses',
    'Awakening',
    'Fates',
    'Echoes',
    'Shadow Dragon / (New) Mystery',
    'The Blazing Blade',
    'The Binding Blade',
    'The Sacred Stones',
    'Radiant Dawn',
    'Path of Radiance',
    'Genealogy of the Holy War',
    'Thracia 776',
    'Tokyo Mirage Sessions ♯FE Encore'
]
main_titles_book_df['Title'] = pd.Categorical(main_titles_book_df['Title'], categories=custom_title_order, ordered=True)
custom_color_map = {
    'Fates': 'blue',
    'Awakening': 'purple',
    'Shadow Dragon / (New) Mystery': 'navy',
    'The Blazing Blade': 'magenta',
    'Echoes': 'gray',
    'The Binding Blade': 'navajowhite',
    'Genealogy of the Holy War': 'cyan',
    'Path of Radiance': 'darksalmon',
    'The Sacred Stones': 'yellowgreen',
    'Heroes': 'red',
    'Thracia 776': 'pink',
    'Three Houses': 'green',
    'Tokyo Mirage Sessions ♯FE Encore': 'yellow',
    'Engage': 'orange',
    'Radiant Dawn': 'brown'
}
# Create a grouped bar chart with custom colors
fig_heroes_per_book = px.bar(main_titles_book_df, x='Book', y='Count', color='Title', barmode='group',
             title='Number of Heroes per Title by Book',
             labels={'Count': 'Number of Heroes', 'Title': 'Game Title'},
             color_discrete_map=custom_color_map)

fig_heroes_per_book.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_heroes_per_book.update_xaxes(dtick=1) # Display all integer ticks
cont_4.plotly_chart(fig_heroes_per_book)

cont_5 = st.container(border=True, width=1000)

main_alt_num_book_count = df_FEH.groupby('Book')['Alt Num'].value_counts()
# Graph of alt number per book
main_alt_num_book_df = main_alt_num_book_count.reset_index(name='Count')
# Convert 'Alt Num' to string to ensure it's treated as discrete categories for grouping
main_alt_num_book_df['Alt Num'] = main_alt_num_book_df['Alt Num'].astype(str)
# Create a grouped bar chart with custom colors
fig_alt_per_book = px.bar(main_alt_num_book_df, x='Book', y='Count', color='Alt Num', barmode='group',
             title="Number of Heroes' X-th Alt by Book",
             labels={'Count': 'Number of Heroes', 'Alt Num': 'X-th alt'}) # Updated labels to be more descriptive
fig_alt_per_book.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_alt_per_book.update_xaxes(dtick=1) # Display all integer ticks
cont_5.plotly_chart(fig_alt_per_book)


# st.plotly_chart(fig, config = {'scrollZoom': False})