import kagglehub
from kagglehub import KaggleDatasetAdapter
import pandas as pd

# print("First 5 records:", df.head())
# print(df.info())

def get_data_full():
    """
    Loads the DataFrame from Kaggle and processes it.
    """
    # --- Download ---

    # Set the path to the Kaggle file
    file_path = "lv40_table.csv"
    # Load the latest version
    df = kagglehub.dataset_load(
    KaggleDatasetAdapter.PANDAS,
    "snoufoxx/fire-emblem-heroes-dataset",
    file_path
    )

    # --- Preprocessing ---

    # Sort by release date
    df.reset_index(drop=True, inplace=True)
    df.sort_values('release', ascending=False, inplace=True)
    df_FEH = df.copy()

    # Match format with API fetch
    df_FEH.rename(columns = {'hero':'Hero','entry':'Title','release':'Release date','majorver':'Book'},inplace=True)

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

    # Convert "Marth" to Lucina
    df_FEH.loc[(df_FEH['Name'] == 'Marth') & (df_FEH['Title'] == 'Awakening'), 'Name'] = 'Lucina'

    # Specify avatar genders
    df_av = df_FEH[df_FEH['Name'].isin(['Kris','Robin','Corrin','Byleth','Alear','Shez'])].copy(deep=True)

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

    # Update index
    df_FEH = df_FEH.iloc[::-1].reset_index(drop=True)

    return df_FEH

print(get_data_full().head())