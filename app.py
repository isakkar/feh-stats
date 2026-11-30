import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from update_data import get_clean_data

st.set_page_config(layout="wide")
st.title("FEH Dashboard")

df_FEH = get_clean_data() # Load the data

# --- Number of alts ---
cont_1 = st.container(border=True)
cont_1_1 = cont_1.container()
cont_1_2 = cont_1.container(horizontal=True)

cont_1_1.write("Characters with the most alts")
names_count = df_FEH['Name'].value_counts()
cont_1_2.space(size="medium")
cont_1_2.dataframe(names_count, width="content")
cont_1_2.space(size="large")

fig_alts = go.Figure(
    data=[go.Bar(x=names_count.index,y=names_count.head(20))],
    layout_title_text="Number of Alts (Top 20)",
)
fig_alts.update_xaxes(tickangle=60)
fig_alts.update_layout(
    xaxis=dict(fixedrange=True),
    yaxis=dict(fixedrange=True)
)
cont_1_2.plotly_chart(fig_alts)

# --- Heroes per title ---
cont_2 = st.container(border=True)

main_titles_count = df_FEH['Title'].value_counts()
fig_titles = px.bar(main_titles_count, x=main_titles_count.index, y=main_titles_count.values,
                    labels={'y': 'Number of heroes', 'x': 'Title'}, title='Number of Heroes per Title')
cont_2.plotly_chart(fig_titles)

# --- Heroes per title by year ---
cont_3 = st.container(border=True)

main_titles_year_count = df_FEH.groupby('Year')['Title'].value_counts()
# Convert the MultiIndex Series to a DataFrame
main_titles_year_df = main_titles_year_count.reset_index(name='Count')
# Titles not in this list will appear at the end, in their default order.
custom_title_order = [
    'Heroes',
    'Shadow Dragon / (New) Mystery',
    'Echoes',
    'Genealogy of the Holy War',
    'Thracia 776',
    'The Binding Blade',
    'The Blazing Blade',
    'The Sacred Stones',
    'Path of Radiance',
    'Radiant Dawn',
    'Awakening',
    'Fates',
    'Three Houses',
    'Engage',
    "Fortune's Weave",
    'Shadows',
    'Tokyo Mirage Sessions ♯FE Encore',
]
# Convert 'Title' column to categorical type with custom order
main_titles_year_df = main_titles_year_df[main_titles_year_df['Title'].isin(custom_title_order)]
main_titles_year_df['Title'] = pd.Categorical(main_titles_year_df['Title'], categories=custom_title_order, ordered=True)
# Define a color map for specific titles
custom_color_map = {
    'Heroes': 'red',
    "Fortune's Weave": 'darkgreen',
    'Shadows': 'black',
    'Engage': 'orange',
    'Three Houses': 'green',
    'Fates': 'blue',
    'Awakening': 'purple',
    'Radiant Dawn': 'brown',
    'Path of Radiance': 'darksalmon',
    'The Sacred Stones': 'yellowgreen',
    'The Blazing Blade': 'magenta',
    'The Binding Blade': 'navajowhite',
    'Thracia 776': 'pink',
    'Genealogy of the Holy War': 'cyan',
    'Echoes': 'gray',
    'Shadow Dragon / (New) Mystery': 'navy',
    'Tokyo Mirage Sessions ♯FE Encore': 'yellow',
}
# Create a grouped bar chart with custom colors
fig_heroes_per_title = px.bar(main_titles_year_df, x='Year', y='Count', color='Title', barmode='group',
             title='Number of Heroes per Title by Year',
             labels={'Count': 'Number of Heroes', 'Title': 'Game Title'},
             color_discrete_map=custom_color_map,
             height=530,
             category_orders={'Title': custom_title_order})
fig_heroes_per_title.update_layout(xaxis_title='Release Year', yaxis_title='Number of Heroes')
cont_3.plotly_chart(fig_heroes_per_title)

# --- Heroes per title by book ---
cont_4 = st.container(border=True)

main_titles_book_count = df_FEH.groupby('Book')['Title'].value_counts()
# Graph of game representation per book
main_titles_book_df = main_titles_book_count.reset_index(name='Count')
main_titles_book_df = main_titles_book_df[main_titles_book_df['Title'].isin(custom_title_order)]
main_titles_book_df['Title'] = pd.Categorical(main_titles_book_df['Title'], categories=custom_title_order, ordered=True)
# Create a grouped bar chart with custom colors
fig_heroes_per_book = px.bar(main_titles_book_df, x='Book', y='Count', color='Title', barmode='group',
             title='Number of Heroes per Title by Book',
             labels={'Count': 'Number of Heroes', 'Title': 'Game Title'},
             color_discrete_map=custom_color_map,
             height=530,
             category_orders={'Title': custom_title_order})

fig_heroes_per_book.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_heroes_per_book.update_xaxes(dtick=1) # Display all integer ticks
cont_4.plotly_chart(fig_heroes_per_book)

# --- Alt number by book ---
tab1, tab2, tab3 = st.tabs(["All", "Seasonals", "Non-seasonals"])

cont_5 = tab1.container(border=True, horizontal=True)

main_alt_num_book_count = df_FEH.groupby('Book')['Alt Num'].value_counts()
# Graph of alt number per book
main_alt_num_book_df = main_alt_num_book_count.reset_index(name='Count')
# Convert 'Alt Num' to string to ensure it's treated as discrete categories for grouping
main_alt_num_book_df['Alt Num'] = main_alt_num_book_df['Alt Num'].astype(str)
# Get mean/median
stats_df = df_FEH.groupby('Book')['Alt Num'].agg(
    Mean='mean',
    Median='median'
).reset_index()

# Sample enough colors from the Viridis sequential colormap to cover all unique 'Alt Num' values
alt_num_categories = sorted(main_alt_num_book_df['Alt Num'].unique(), key=int)
num_colors = len(alt_num_categories)
discrete_gradient_colors = px.colors.sample_colorscale(
    px.colors.sequential.Plasma,
    [n / (num_colors - 1) for n in range(num_colors)]
)

# Create a grouped bar chart with custom colors
fig_alt_per_book = px.bar(main_alt_num_book_df, x='Book', y='Count', color='Alt Num', barmode='group',
             title="Number of Heroes' X-th Alt by Book",
             labels={'Count': 'Number of Heroes', 'Alt Num': 'X-th alt'},
             color_discrete_sequence=discrete_gradient_colors) # Apply gradient per book
fig_alt_per_book.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_alt_per_book.update_xaxes(dtick=1) # Display all integer ticks
fig_alt_per_book.update_layout(
    updatemenus=[
        {
            'type': 'buttons',
            'direction': 'down',
            'showactive': True,
            'x': 1.0,  # Button position on X-axis
            'y': 1.15, # Button position on Y-axis (above the plot)
            'buttons': [
                {
                    'label': 'Zoom to Last Book',
                    'method': 'relayout',
                    'args': [
                        {
                            'xaxis.range': [9.6, 10.4], # X range
                            'yaxis.range': [0, 35]      # Y range
                        }
                    ]
                }
            ]
        }
    ]
)
cont_5.plotly_chart(fig_alt_per_book, height=480)
cont_5_2 = cont_5.container(border=True, width="content")
cont_5_2.write("Statistics of Alt Number  \nFor Each Book")
cont_5_2.dataframe(stats_df, width="content", hide_index=True)

# --- Seasonal filter ---
cont_6 = tab2.container(border=True, horizontal=True)

# Filter to keep seasonals
seasonal_df = df_FEH[df_FEH['Rarities'].apply(lambda x: 'Special' in x if isinstance(x, list) else False)]
main_alt_num_book_count_seasonal = seasonal_df.groupby('Book')['Alt Num'].value_counts() # Count
main_alt_num_book_df_seasonal = main_alt_num_book_count_seasonal.reset_index(name='Count')
main_alt_num_book_df_seasonal['Alt Num'] = main_alt_num_book_df_seasonal['Alt Num'].astype(str)
fix_order = sorted(main_alt_num_book_df_seasonal['Alt Num'].unique(), key=float) # Fix order
# Get mean/median
stats_df_seasonal = seasonal_df.groupby('Book')['Alt Num'].agg(
    Mean='mean',
    Median='median'
).reset_index()

# Full category list
full_alt_categories = sorted(main_alt_num_book_df['Alt Num'].unique(), key=int)
all_books = sorted(main_alt_num_book_df['Book'].unique())
color_map = dict(zip(full_alt_categories, discrete_gradient_colors)) # New color map

# Update data with missing values
main_alt_num_book_df_seasonal = (
    main_alt_num_book_df_seasonal.set_index(['Book', 'Alt Num'])
    .reindex(pd.MultiIndex.from_product([all_books, full_alt_categories],names=['Book', 'Alt Num']),fill_value=0)
    .reset_index()
)

# Create graph
fig_alt_per_book_seasonal = px.bar(
    main_alt_num_book_df_seasonal, 
    x='Book',
    y='Count',
    color='Alt Num',
    barmode='group',
    title="Number of Heroes' X-th Alt by Book (Seasonals Only)",
    labels={'Count': 'Number of Seasonal Heroes', 'Alt Num': 'X-th alt'},
    category_orders={'Alt Num': full_alt_categories},  # Applies the correct order
    color_discrete_map=color_map
)
fig_alt_per_book_seasonal.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_alt_per_book_seasonal.update_xaxes(dtick=1) # Display all integer ticks
fig_alt_per_book_seasonal.update_layout(updatemenus=[{
    'type': 'buttons',
    'direction': 'down',
    'showactive': True,
    'x': 1.0,  # Button position on X-axis
    'y': 1.15, # Button position on Y-axis (above the plot)
    'buttons': [{
        'label': 'Zoom to Last Book',
        'method': 'relayout',
        'args': [
            {
                'xaxis.range': [9.6, 10.4], # X range
                'yaxis.range': [0, 10]      # Y range
            }
        ]
    }]
}])
cont_6.plotly_chart(fig_alt_per_book_seasonal, height=480)
cont_6_2 = cont_6.container(border=True, width="content")
cont_6_2.write("Statistics of Alt Number  \nFor Each Book")
cont_6_2.dataframe(stats_df_seasonal, width="content", hide_index=True)

# --- Non-seasonal filter ---
cont_7 = tab3.container(border=True, horizontal=True)

# Filter to remove seasonals
nonseasonal_df = df_FEH[df_FEH['Rarities'].apply(lambda x: 'Special' not in x if isinstance(x, list) else False)]
main_alt_num_book_count_nonseasonal = nonseasonal_df.groupby('Book')['Alt Num'].value_counts() # Count
main_alt_num_book_df_nonseasonal = main_alt_num_book_count_nonseasonal.reset_index(name='Count')
main_alt_num_book_df_nonseasonal['Alt Num'] = main_alt_num_book_df_nonseasonal['Alt Num'].astype(str)
fix_order = sorted(main_alt_num_book_df_nonseasonal['Alt Num'].unique(), key=float) # Fix order
# Get mean/median
stats_df_nonseasonal = nonseasonal_df.groupby('Book')['Alt Num'].agg(
    Mean='mean',
    Median='median'
).reset_index()

# Update data with missing values
main_alt_num_book_df_nonseasonal = (
    main_alt_num_book_df_nonseasonal.set_index(['Book', 'Alt Num'])
    .reindex(pd.MultiIndex.from_product([all_books, full_alt_categories],names=['Book', 'Alt Num']),fill_value=0)
    .reset_index()
)

# Create graph
fig_alt_per_book_nonseasonal = px.bar(
    main_alt_num_book_df_nonseasonal, 
    x='Book',
    y='Count',
    color='Alt Num',
    barmode='group',
    title="Number of Heroes' X-th Alt by Book (Excluding Seasonals)",
    labels={'Count': 'Number of Heroes', 'Alt Num': 'X-th alt'},
    category_orders={'Alt Num': full_alt_categories},
    color_discrete_map=color_map
)
fig_alt_per_book_nonseasonal.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_alt_per_book_nonseasonal.update_xaxes(dtick=1) # Display all integer ticks
fig_alt_per_book_nonseasonal.update_layout(updatemenus=[{
    'type': 'buttons',
    'direction': 'down',
    'showactive': True,
    'x': 1.0,  # Button position on X-axis
    'y': 1.15, # Button position on Y-axis (above the plot)
    'buttons': [{
        'label': 'Zoom to Last Book',
        'method': 'relayout',
        'args': [
            {
                'xaxis.range': [9.6, 10.4], # X range
                'yaxis.range': [0, 28]      # Y range
            }
        ]
    }]
}])
cont_7.plotly_chart(fig_alt_per_book_nonseasonal, height=480)
cont_7_2 = cont_7.container(border=True, width="content")
cont_7_2.write("Statistics of Alt Number  \nFor Each Book")
cont_7_2.dataframe(stats_df_nonseasonal, width="content", hide_index=True)



# --- Backpacks title ---
cont_8 = st.container(border=True, horizontal=True)
# cont_8.dataframe(df_FEH)

back_df = df_FEH[df_FEH['Rarities'].apply(lambda x: 'Emblem' not in x if isinstance(x, list) else False)]
back_df = back_df[~back_df['Title 2'].isna()]
back_titles_book_count = back_df.groupby('Book')['Title 2'].value_counts()
# Graph of game representation per book
back_titles_book_df = back_titles_book_count.reset_index(name='Count')
back_titles_book_df = back_titles_book_df[back_titles_book_df['Title 2'].isin(custom_title_order)]
back_titles_book_df['Title 2'] = pd.Categorical(back_titles_book_df['Title 2'], categories=custom_title_order, ordered=True)
# Create a grouped bar chart with custom colors
fig_back_heroes_per_book = px.bar(back_titles_book_df, x='Book', y='Count', color='Title 2', barmode='group',
             title='Number of Backpack Heroes per Title by Book',
             labels={'Count': 'Number of Heroes', 'Title': 'Game Title', 'Title 2': 'Backpack Title'},
             color_discrete_map=custom_color_map,
             category_orders={'Title 2': custom_title_order},
             range_y=[0, 4])

fig_back_heroes_per_book.update_layout(xaxis_title='Book', yaxis_title='Number of Heroes')
fig_back_heroes_per_book.update_xaxes(dtick=1) # Display all integer ticks
cont_8.plotly_chart(fig_back_heroes_per_book)