import requests
from bs4 import BeautifulSoup
import pandas as pd
import copy
import streamlit as st


# --- Fetch the data ---
@st.cache_data(ttl=86400, show_spinner="Fetching data...")
def get_clean_data():
    """
    Fetches raw data, processes it, and returns a clean DataFrame.
    """

    URL = "https://feheroes.fandom.com/api.php"
    PARAMS = {
        "action": "parse",
        "page": "List_of_Heroes",
        "prop": "text",
        "formatversion": "2",
        "format": "json"
    }

    response = requests.get(url=URL, params=PARAMS)
    data = response.json()

    # The HTML content is stored here
    html_content = data["parse"]["text"]
    # Parse it
    soup = BeautifulSoup(html_content, 'html.parser')

    table = soup.find('table')

    if not table:
        raise ValueError("No table found in the HTML content.")


    # Extract headers
    first_row = table.find('tr')
    if not first_row:
        raise ValueError("No rows found in the table.")
    headers = []
    for th in first_row.find_all(['th', 'td']):  # Headers can be in th or td
        temp_cell = copy.copy(th) # Clone cell to process img tags
        for img in temp_cell.find_all('img'):
            alt_text = img.get('alt', '')
            img.replace_with(alt_text)
        header_text = temp_cell.get_text(strip=True).replace('\xa0', ' ')
        headers.append(header_text if header_text else "Icon") # Use "Icon" for empty headers, if any

    # Extract body rows (starting from the second row)
    rows = []
    # Iterate from the second row onwards
    for tr in table.find_all('tr')[1:]: # Skip the first row (headers)
        row_data = []
        for td in tr.find_all(['td', 'th']):
            temp_cell = copy.copy(td)
            for img in temp_cell.find_all('img'):
                alt_text = img.get('alt', '')
                img.replace_with(alt_text)
            cell_text = temp_cell.get_text(separator='\n', strip=True)
            clean_text = cell_text.replace('\xa0', ' ')
            row_data.append(clean_text)
        rows.append(row_data)

    # Ensure the number of columns matches for all rows and headers
    if not headers:
        raise ValueError("Extracted headers list is empty.")
    # Filter out rows that do not have the same number of columns as the headers
    cleaned_rows = [row for row in rows if len(row) == len(headers)]
    # Build DataFrame
    df = pd.DataFrame(cleaned_rows, columns=headers)

    # --- Preprocessing ---

    # Sort by release date
    df.reset_index(drop=True, inplace=True)
    df.sort_values('Release date', ascending=False, inplace=True)
    df_FEH = df.copy()

    # Add new column for secondary title
    df_FEH.drop('Entry', axis=1, inplace=True)
    df_FEH.insert(3, "Title", pd.NA)
    df_FEH.insert(4, "Title 2", pd.NA)

    # Split titles
    titles = df_FEH['Appears in'].apply(lambda s: s.split('\n'))
    titles_df = titles.apply(pd.Series)
    titles_df.rename(columns = {0: "Title", 1: "Title 2"}, inplace = True)

    # Put titles in df
    df_FEH['Title'] = titles_df['Title']
    df_FEH['Title 2'] = titles_df['Title 2']

    # Remove extra words
    df_FEH['Title'] = df_FEH['Title'].apply(lambda s: s.replace('Fire Emblem: ','').replace('Fire Emblem ','').replace('Fire Emblem',''))
    df_FEH['Title 2'] = df_FEH['Title 2'].apply(lambda s: s.replace('Fire Emblem: ','').replace('Fire Emblem ','').replace('Fire Emblem','') if isinstance(s, str) else s) #  Don't apply to NaN values

    # Merge & fix titles
    df_FEH['Title'] = df_FEH['Title'].replace(["Mystery of the Emblem","New Mystery of the Emblem","Shadow Dragon and the Blade of Light"], 'Shadow Dragon / (New) Mystery')
    df_FEH['Title 2'] = df_FEH['Title 2'].replace(["Mystery of the Emblem","New Mystery of the Emblem","Shadow Dragon and the Blade of Light"], 'Shadow Dragon / (New) Mystery')
    df_FEH['Title'] = df_FEH['Title'].replace('Echoes: Shadows of Valentia', 'Echoes')
    df_FEH['Title 2'] = df_FEH['Title 2'].replace('Echoes: Shadows of Valentia', 'Echoes')
    df_FEH['Title'] = df_FEH['Title'].replace('Warriors: Three Hopes', 'Three Houses')
    df_FEH['Title 2'] = df_FEH['Title 2'].replace('Warriors: Three Hopes', 'Three Houses')

    # Get unit name
    def get_first_word(s):
        """
        Returns the first word of a string, excluding a trailing colon if present.
        """
        if not s:
            return ""

        words = s.split()
        if not words:
            return ""

        first_word = words[0]
        if first_word.endswith(':'):
            return first_word[:-1]
        return first_word

    def extract_name(row):
        name = get_first_word(row['Hero'])
        row['Name'] = name
        return row

    df_FEH.insert(2, "Name", pd.NA)
    df_FEH = df_FEH.apply(extract_name, axis=1)

    # Column for year
    def extract_year_value(date_string):
        if pd.isna(date_string):
            return pd.NA
        return str(date_string).split('-')[0]

    df_FEH['Year'] = df_FEH['Release date'].apply(extract_year_value)

    # Column for book
    df_FEH['Release date'] = pd.to_datetime(df_FEH['Release date']) # Convert column to date type
    date_book_map = {
        pd.to_datetime('2025-12-05'): 10,
        pd.to_datetime('2024-12-05'): 9,
        pd.to_datetime('2023-12-06'): 8,
        pd.to_datetime('2022-12-05'): 7,
        pd.to_datetime('2021-12-06'): 6,
        pd.to_datetime('2020-12-08'): 5,
        pd.to_datetime('2019-12-05'): 4,
        pd.to_datetime('2018-12-11'): 3,
        pd.to_datetime('2017-11-28'): 2,
        pd.to_datetime('2017-02-03'): 1
    }

    def get_book(release_date):
        if pd.isna(release_date):
            return pd.NA

        # Sort the map by date in descending order
        sorted_map_items = sorted(date_book_map.items(), key=lambda item: item[0], reverse=True)

        for map_date, book_number in sorted_map_items:
            if release_date >= map_date:
                return book_number
        # If the release date is before all dates in the map, assign Book 1
        return 1
    df_FEH['Book'] = df_FEH['Release date'].apply(get_book)

    # Convert "Marth" to Lucina
    df_FEH.loc[(df_FEH['Name'] == 'Marth') & (df_FEH['Title'] == 'Awakening'), 'Name'] = 'Lucina'

    # Specify avatar genders (& age)
    df_av = df_FEH[df_FEH['Name'].isin(['Kris','Robin','Corrin','Byleth','Alear','Shez','Tiki'])].copy(deep=True)

    # Kris
    df_av.loc[df_av.Hero.str.contains('Unsung') & df_av.Hero.str.contains('Kris'), 'Name'] = "F!Kris"
    df_av.loc[~df_av.Hero.str.contains('Unsung') & df_av.Hero.str.contains('Kris'), 'Name'] = "M!Kris"
    # Robin
    search_strings = ['Mystery Tactician', 'Seaside Tactician','Fell Vessel','Fall Vessel','Tactful Deliverer','Fell Tactician','Vessels of Fate','Right Hand']
    regex_pattern = '|'.join(search_strings)
    df_av.loc[df_av['Hero'].str.contains(regex_pattern, case=False) & df_av.Hero.str.contains('Robin'), 'Name'] = "F!Robin"
    df_av.loc[~df_av.Name.str.contains('F!', case=False, na=False) & df_av.Hero.str.contains('Robin', case=False, na=False), 'Name'] = "M!Robin"
    # Corrin
    search_strings = ['Fateful Prince','Enjoying Tradition','Dream Prince','Bloodbound Beast','Daylight Ninja Act','Celestial Sorcerer','Child of Dawn','Young']
    regex_pattern = '|'.join(search_strings)
    df_av.loc[df_av['Hero'].str.contains(regex_pattern, case=False) & df_av.Hero.str.contains('Corrin'), 'Name'] = "M!Corrin"
    df_av.loc[~df_av.Name.str.contains('M!', case=False, na=False) & df_av.Hero.str.contains('Corrin', case=False, na=False), 'Name'] = "F!Corrin"
    # Byleth
    search_strings = ['Proven Professor',"Fell Star's Duo",'The Fódlan Light','Sublime Light','Vengeance Vessel','Cheer Power']
    regex_pattern = '|'.join(search_strings)
    df_av.loc[df_av['Hero'].str.contains(regex_pattern, case=False) & df_av.Hero.str.contains('Byleth'), 'Name'] = "F!Byleth"
    df_av.loc[~df_av.Name.str.contains('F!', case=False, na=False) & df_av.Hero.str.contains('Byleth', case=False, na=False), 'Name'] = "M!Byleth"
    # Alear
    search_strings = ['Dragon Youth','Engaging Fire','Gifted Dragons','Fell Dragon Child']
    regex_pattern = '|'.join(search_strings)
    df_av.loc[df_av['Hero'].str.contains(regex_pattern, case=False) & df_av.Hero.str.contains('Alear'), 'Name'] = "M!Alear"
    df_av.loc[~df_av.Name.str.contains('M!', case=False, na=False) & df_av.Hero.str.contains('Alear', case=False, na=False), 'Name'] = "F!Alear"
    # Shez
    search_strings = ['Rising Mercenary','Mercenary Shade','Dual Sword Master','Ninja Mercenary']
    regex_pattern = '|'.join(search_strings)
    df_av.loc[df_av['Hero'].str.contains(regex_pattern, case=False) & df_av.Hero.str.contains('Shez'), 'Name'] = "M!Shez"
    df_av.loc[~df_av.Name.str.contains('M!', case=False, na=False) & df_av.Hero.str.contains('Shez', case=False, na=False), 'Name'] = "F!Shez"
    # Tiki
    search_strings = ["Naga's Voice","Summering Scion","Fated Divinity", "Bridal Reflections","Everlasting Voice"]
    regex_pattern = "|".join(search_strings)
    df_av.loc[df_av['Hero'].str.contains(regex_pattern, case=False) & df_av.Hero.str.contains('Tiki'), 'Name'] = "A!Tiki"
    df_av.loc[~df_av.Name.str.contains('A!', case=False, na=False) & df_av.Hero.str.contains('Tiki', case=False, na=False), 'Name'] = "Y!Tiki"
    df_FEH.update(df_av[['Name']])

    # Column for alt number
    list_names = df_FEH['Name'].unique()
    alt_numbers = dict((n, 1) for n in list_names) # Start at number 1
    df_FEH.sort_values('Release date', ascending=True, inplace=True) # Order by earlier first
    for index, row in df_FEH.iterrows(): # Iterate over rows with their index and data
        df_FEH.loc[index, 'Alt Num'] = alt_numbers[row['Name']] # Set value for column "Alt Num" to current number for their name
        alt_numbers[row['Name']] += 1 # Increase value
    df_FEH.sort_values('Release date', ascending=False, inplace=True) # Order by latest first
    df_FEH['Alt Num'] = df_FEH['Alt Num'].astype('int')

    # Convert rarities into correct data
    df_FEH['Rarities'] = df_FEH['Rarities'].apply(lambda s: s.replace('—', '').replace('★', '').replace('\n ', '\n').replace('\n\n', '\n').strip().split('\n'))
    # all_rarities = [item for sublist in df_FEH['Rarities'] for item in sublist]
    # unique_rarities = sorted(list(set(all_rarities)))

    # Update index
    df_FEH = df_FEH.iloc[::-1].reset_index(drop=True)

    return df_FEH
