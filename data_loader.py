import pandas as pd
import pycountry

# ==========================================
# 1. LOAD RAW DATA (from local file)
# ==========================================
def load_raw_data():
    """Load the dataset from a local CSV file, keeping interesting columns."""
    # The file 'recipeData.csv' must be in the same folder as this script.
    df = pd.read_csv("recipeData.csv", encoding='latin-1')
    cols = [
        'BeerID', 'Name', 'Style', 'ABV', 'IBU', 'Color', 'OG', 'FG',
        'BrewMethod', 'BoilTime', 'MashThickness', 'PitchRate',
        'PrimaryTemp', 'PrimingMethod', 'PrimingAmount'
    ]
    return df[cols].copy()

# ==========================================
# 2. CLEAN AND ENRICH DATAFRAME
# ==========================================
def clean_dataframe(df):
    """Convert columns, fill missing values, trim strings, limit to 5000 rows."""
    # Numeric columns with fill
    df['ABV']   = pd.to_numeric(df['ABV'], errors='coerce').fillna(0)
    df['IBU']   = pd.to_numeric(df['IBU'], errors='coerce').fillna(0)
    df['Color'] = pd.to_numeric(df['Color'], errors='coerce').fillna(0)
    df['FG']    = pd.to_numeric(df['FG'], errors='coerce').fillna(1.0)
    df['OG']    = pd.to_numeric(df['OG'], errors='coerce').fillna(1.0)
    df['BoilTime']      = pd.to_numeric(df['BoilTime'], errors='coerce').fillna(0)
    df['MashThickness'] = pd.to_numeric(df['MashThickness'], errors='coerce').fillna(0)
    df['PitchRate']     = pd.to_numeric(df['PitchRate'], errors='coerce').fillna(0)
    df['PrimaryTemp']   = pd.to_numeric(df['PrimaryTemp'], errors='coerce').fillna(0)
    df['PrimingAmount'] = pd.to_numeric(df['PrimingAmount'], errors='coerce').fillna(0)
    # String columns
    df['Name']          = df['Name'].astype(str).str.strip()
    df['Style']         = df['Style'].astype(str).str.strip()
    df['BrewMethod']    = df['BrewMethod'].astype(str).str.strip().fillna('Unknown')
    df['PrimingMethod'] = df['PrimingMethod'].astype(str).str.strip().fillna('None')
    # Drop rows without essential info
    df = df.dropna(subset=['Name', 'Style'])
    # For performance, keep first 5000 rows
    df = df.head(5000)
    return df

# ==========================================
# 3. NORMALIZATION HELPERS (for radar chart)
# ==========================================
def norm_abv(x):   return (x / 15.0) * 100
def norm_ibu(x):   return (x / 120.0) * 100
def norm_color(x): return (x / 40.0) * 100
def norm_og(x):    return ((x - 1) / (1.15 - 1)) * 100
def norm_fg(x):    return ((x - 1) / (1.10 - 1)) * 100

# ==========================================
# 4. BEER COLOUR HELPER
# ==========================================
def srm_to_hex(srm):
    """Convert SRM colour to a hex string."""
    if srm <= 2:   return "#F3F9CB"
    elif srm <= 5:  return "#F5E7A2"
    elif srm <= 8:  return "#E4B653"
    elif srm <= 12: return "#C48235"
    elif srm <= 20: return "#844716"
    elif srm <= 30: return "#461E05"
    else:           return "#080503"

# ==========================================
# 5. STYLE‑TO‑COUNTRY MAPPING
# ==========================================
STYLE_TO_COUNTRY = {
    # United States
    "American IPA": "United States", "American Pale Ale": "United States",
    "American Amber Ale": "United States", "American Brown Ale": "United States",
    "American Porter": "United States", "American Stout": "United States",
    "American Wheat Beer": "United States", "American Light Lager": "United States",
    "American Lager": "United States", "Cream Ale": "United States",
    "California Common": "United States", "Blonde Ale": "United States",
    "Imperial Stout": "United States", "American Barleywine": "United States",
    "Double IPA": "United States", "Session IPA": "United States",
    "Black IPA": "United States", "American Strong Ale": "United States",
    "American Wild Ale": "United States", "Brett Beer": "United States",
    "Mixed-Fermentation Sour Beer": "United States", "Specialty IPA": "United States",
    "Hazy IPA": "United States", "New England IPA": "United States",
    "West Coast IPA": "United States",
    # Belgium
    "Belgian Dubbel": "Belgium", "Belgian Tripel": "Belgium",
    "Belgian Quadrupel": "Belgium", "Belgian Golden Strong Ale": "Belgium",
    "Belgian Dark Strong Ale": "Belgium", "Belgian Blond Ale": "Belgium",
    "Belgian Pale Ale": "Belgium", "Saison": "Belgium", "Witbier": "Belgium",
    "Lambic": "Belgium", "Gueuze": "Belgium", "Fruit Lambic": "Belgium",
    "Flanders Red Ale": "Belgium", "Oud Bruin": "Belgium",
    # Germany
    "German Pilsner": "Germany", "Munich Helles": "Germany",
    "Dunkel": "Germany", "Hefeweizen": "Germany", "Weizenbock": "Germany",
    "Berliner Weisse": "Germany", "Altbier": "Germany", "Kölsch": "Germany",
    "Gose": "Germany", "Rauchbier": "Germany", "Bock": "Germany",
    "Doppelbock": "Germany", "Eisbock": "Germany", "Schwarzbier": "Germany",
    "Märzen": "Germany", "Festbier": "Germany", "Kellerbier": "Germany",
    "Roggenbier": "Germany", "Dampfbier": "Germany", "Zoiglbier": "Germany",
    # England
    "English Bitter": "England", "English Mild": "England",
    "English Brown Ale": "England", "English Porter": "England",
    "English Stout": "England", "English IPA": "England",
    "English Barleywine": "England", "ESB": "England", "Old Ale": "England",
    "Strong Ale": "England", "British Strong Ale": "England",
    "Sweet Stout": "England", "Oatmeal Stout": "England", "Milk Stout": "England",
    # Scotland
    "Scottish Light": "Scotland", "Scottish Heavy": "Scotland",
    "Scottish Export": "Scotland", "Scottish Ale": "Scotland",
    "Wee Heavy": "Scotland", "Scotch Ale": "Scotland",
    # Ireland
    "Irish Stout": "Ireland", "Irish Red Ale": "Ireland",
    "Irish Extra Stout": "Ireland",
    # Czech Republic
    "Czech Pilsner": "Czech Republic", "Czech Pale Lager": "Czech Republic",
    "Czech Amber Lager": "Czech Republic", "Czech Dark Lager": "Czech Republic",
    # Austria
    "Vienna Lager": "Austria",
    # France
    "Bière de Garde": "France", "French Cidre": "France",
    # Italy
    "Italian Grape Ale": "Italy",
    # Poland
    "Grodziskie": "Poland",
    # Finland
    "Sahti": "Finland",
    # Norway
    "Norwegian Farmhouse Ale": "Norway",
    # Sweden
    "Gotlandsdricke": "Sweden",
    # Netherlands
    "Dutch Kuit": "Netherlands",
    # Japan
    "Japanese Rice Lager": "Japan",
    # Australia / New Zealand
    "Australian Sparkling Ale": "Australia",
    "New Zealand Pilsner": "New Zealand",
}

def country_to_iso3(country_name):
    """Convert country name to ISO3 code"""
    try:
        return pycountry.countries.get(name=country_name).alpha_3
    except:
        lookup = {
            "United States": "USA", "Germany": "DEU", "Belgium": "BEL",
            "England": "GBR", "Scotland": "GBR", "Ireland": "IRL",
            "Czech Republic": "CZE", "Austria": "AUT", "France": "FRA",
            "Italy": "ITA", "Netherlands": "NLD", "Spain": "ESP",
            "Poland": "POL", "Finland": "FIN", "Norway": "NOR",
            "Sweden": "SWE", "Japan": "JPN", "Australia": "AUS",
            "New Zealand": "NZL"
        }
        return lookup.get(country_name, "USA")

def prepare_country_data(df):
    """Aggregate recipe counts by country (ISO3) for the world map."""
    style_counts = df['Style'].value_counts().reset_index()
    style_counts.columns = ['Style', 'Recipe_Count']
    style_counts['Country'] = style_counts['Style'].map(STYLE_TO_COUNTRY)
    style_counts = style_counts.dropna(subset=['Country'])
    style_counts['ISO3'] = style_counts['Country'].apply(country_to_iso3)
    country_agg = style_counts.groupby('ISO3')['Recipe_Count'].sum().reset_index()
    country_agg['Country'] = country_agg['ISO3'].apply(
        lambda x: pycountry.countries.get(alpha_3=x).name
    )
    return country_agg

# ==========================================
# 6. MAIN: BUILD AND EXPORT GLOBAL DATAFRAMES
# ==========================================
def build_data():
    """Return the cleaned beer dataframe and the country summary."""
    raw = load_raw_data()
    df = clean_dataframe(raw)
    country_df = prepare_country_data(df)
    return df, country_df

# Create the global objects used by the app
df, COUNTRY_DF = build_data()