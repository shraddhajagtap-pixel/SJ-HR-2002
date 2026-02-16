import pandas as pd
from sqlalchemy import create_engine, String, text
from urllib.parse import quote
import numpy as np
from datetime import datetime
import re

# source_engine = create_engine("mysql://rahul:%s@192.168.0.115:3306/Haryana_rera" % quote("Rahul@2025db"))
# source_engine = create_engine("mysql://rahul:%s@192.168.0.7:3306/haryana_rera" % quote("Rahul@$2504"))
# target_engine = create_engine("mysql://Rahul:%s@192.168.0.70:3306/finalReraData"% quote("Rahul@2025"))

source_engine = create_engine("mysql://Shraddha:%s@localhost:3306/haryana_rera" % quote("Smart@2025"))
# target_engine = create_engine("mysql://Shraddha:%s@localhost:3306/haryana_rera" % quote("Smart@2025"))
target_engine = create_engine("mysql://shraddha:%s@192.168.0.116:3306/finalReraData" % quote("Efcdata@2025"))

now = datetime.now()
month = now.strftime("%b")
year = now.year

def capitalize_words(s):
    if pd.isna(s):
        return s
    return str(s).title()

def clean_string(s):
    if pd.isna(s):
        return s
    return ' '.join(str(s).split())

def extract_date(cert):
    if pd.isna(cert):
        return None
    match = re.search(r'DATED (\d{1,2}[-.]\d{1,2}[-.]\d{4})', str(cert))
    if match:
        date_str = match.group(1)
        # Replace . with - for consistency
        date_str = date_str.replace('.', '-')
        try:
            return pd.to_datetime(date_str, format='%d-%m-%Y')
        except:
            return None
    return None

def clean_phone(phone):
    if pd.isna(phone):
        return None
    # Keep only digits
    cleaned = re.sub(r'\D', '', str(phone))
    return cleaned if cleaned else None

def clean_cin(cin):
    if pd.isna(cin):
        return None
    cin_str = str(cin).strip()
    if cin_str and cin_str[0].isalpha():
        return cin_str
    return None

def read_source_tables():
    try:
        print("Reading Gurugram tables...")
        gurugram_main = pd.read_sql("SELECT * FROM Haryana_rera.tbl_gurugram_rera_main_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        gurugram_main = pd.concat(gurugram_main, ignore_index=True)

        gurugram_promoter = pd.read_sql("SELECT * FROM Haryana_rera.tbl_gurugram_rera_promoter_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        gurugram_promoter = pd.concat(gurugram_promoter, ignore_index=True)

        gurugram_land = pd.read_sql("SELECT * FROM Haryana_rera.tbl_gurugram_rera_land_details WHERE LandUsage = 'Total' AND COALESCE(srno, '') = '' AND Month = %s",source_engine, chunksize=10000,params=(month,))
        gurugram_land = pd.concat(gurugram_land, ignore_index=True)

        gurugram_project = pd.read_sql("SELECT * FROM Haryana_rera.tbl_gurugram_rera_project_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        gurugram_project = pd.concat(gurugram_project, ignore_index=True)

        gurugram_unit = pd.read_sql("SELECT * FROM Haryana_rera.tbl_gurugram_rera_unit_details WHERE PlotApartmentType = 'Total' AND Month = %s",source_engine, chunksize=10000,params=(month,))
        gurugram_unit = pd.concat(gurugram_unit, ignore_index=True)

        print("Reading Panchkula tables...")
        panchkula_main = pd.read_sql("SELECT * FROM Haryana_rera.tbl_panchkula_rera_main_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        panchkula_main = pd.concat(panchkula_main, ignore_index=True)

        panchkula_promoter = pd.read_sql("SELECT * FROM Haryana_rera.tbl_panchkula_rera_promoter_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        panchkula_promoter = pd.concat(panchkula_promoter, ignore_index=True)

        panchkula_land = pd.read_sql("SELECT * FROM Haryana_rera.tbl_panchkula_rera_land_details WHERE LandUsage = 'Total' AND COALESCE(srno, '') = '' AND Month = %s",source_engine, chunksize=10000,params=(month,))
        panchkula_land = pd.concat(panchkula_land, ignore_index=True)

        panchkula_project = pd.read_sql("SELECT * FROM Haryana_rera.tbl_panchkula_rera_project_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        panchkula_project = pd.concat(panchkula_project, ignore_index=True)

        panchkula_unit = pd.read_sql("SELECT * FROM Haryana_rera.tbl_panchkula_rera_unit_details WHERE PlotApartmentType = 'Total' AND Month = %s",source_engine, chunksize=10000,params=(month,))
        panchkula_unit = pd.concat(panchkula_unit, ignore_index=True)

        gurugram_unit_all = pd.read_sql("SELECT Rerano, PlotApartmentType FROM Haryana_rera.tbl_gurugram_rera_unit_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        gurugram_unit_all = pd.concat(gurugram_unit_all, ignore_index=True)

        panchkula_unit_all = pd.read_sql("SELECT Rerano, PlotApartmentType FROM Haryana_rera.tbl_panchkula_rera_unit_details WHERE Month = %s",source_engine, chunksize=10000,params=(month,))
        panchkula_unit_all = pd.concat(panchkula_unit_all, ignore_index=True)

        print("Data reading completed.")
        return {
            'gurugram': {
                'main': gurugram_main,
                'promoter': gurugram_promoter,
                'land': gurugram_land,
                'project': gurugram_project,
                'unit': gurugram_unit,
                'unit_all': gurugram_unit_all
            },
            'panchkula': {
                'main': panchkula_main,
                'promoter': panchkula_promoter,
                'land': panchkula_land,
                'project': panchkula_project,
                'unit': panchkula_unit,
                'unit_all': panchkula_unit_all
            }
        }
    except Exception as e:
        print(f"Error in reading tables: {e}")
        return None

def process_gurugram_data(tables):
    try:
        print("Processing Gurugram data...")
        df = tables['gurugram']['main'].copy()
        df = df.merge(tables['gurugram']['promoter'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_promoter'))
        df = df.merge(tables['gurugram']['land'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_land'))
        df = df.merge(tables['gurugram']['project'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_project'))
        df = df.merge(tables['gurugram']['unit'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_unit'))
        
        df['projectReraId'] = df['Projectid']
        df['projectName'] = df['Projectname'].apply(lambda x: clean_string(capitalize_words(x)))
        df['projectName'] = df['Projectname'].str.replace('"', '', regex=False)
        df['address'] = df['Projectlocation'].apply(capitalize_words)
        df['tehsil'] = df['Tehsil'].apply(capitalize_words)
        df['district'] = df['Projectdistrict'].apply(capitalize_words)
        df['completionDate'] = pd.to_datetime(df['Registrationupto'], format='%d/%m/%Y', errors='coerce')
        df['state'] = 'Haryana'
        df['developerName'] = df['Builder'].str.strip('.').apply(capitalize_words)
        df['emailId'] = df['EmailId'].str.lower()
        df['mobileNo'] = df['Phonemobile'].apply(clean_phone)
        df['landlineNo'] = df['Phonelandline'].where(df['Phonelandline'].notna() & (df['Phonelandline'] != ''), None)
        df['cin'] = df['CinNo'].apply(clean_cin)
        df['siteLandline'] = df['SiteLandline'].where(df['SiteLandline'].notna() & (df['SiteLandline'] != ''), None)
        df['siteMobile'] = df['SiteMobile'].where(df['SiteMobile'].notna() & (df['SiteMobile'] != ''), None)
        df['siteContactPerson'] = df['ContactPerson'].where(df['ContactPerson'].notna() & (df['ContactPerson'] != ''), None).apply(capitalize_words)
        df['totalLandArea'] = (df['AreaAcres'] * 43560).round()
        df['projectArea'] = (df['Size'] * 10.7639).round()
        df['totalunits'] = df['TotalUnits'].astype(float).round()
        df['totalCarpetArea'] = (df['TotalArea'] * 10.7639).round()
        df['totalSoldUnits'] = df['Sold'].astype(float)
        df['totalunsoldUnits'] = df['Unsold'].astype(float)
        df['towerCount'] = df['Towers']
        
        df['promoterName'] = df['NameAndRegisteredAddressOfTheCompany']
        df['promoterPhMob'] = df['Phonemobile'].apply(clean_phone)
        df['promoterPhLand'] = df['Phonelandline']
        df['promoterEmail'] = df['EmailId']
        df['promoterWebsite'] = df['Website']
        df['promoterCin'] = df['CinNo'].apply(clean_cin)
        df['promoterPan'] = df['PanNo']
        df['promoterReraId'] = df['Rerano']

        df['completionDate'] = pd.to_datetime(df['Registrationupto'], format='%d/%m/%Y', errors='coerce').dt.date
        df['projectStartDate'] = df['Certificatenumber'].apply(extract_date)
        df['projectStartDate'] = pd.to_datetime(df['projectStartDate'], errors='coerce').dt.date
    
        
        result = df[['projectReraId', 'projectName', 'address', 'tehsil', 'district', 'completionDate', 'state', 'developerName', 'emailId', 'mobileNo', 'landlineNo', 'cin', 'siteLandline', 'siteMobile', 'siteContactPerson', 'totalLandArea', 'projectArea', 'totalunits', 'totalCarpetArea', 'totalSoldUnits', 'totalunsoldUnits', 'towerCount', 'promoterName', 'promoterPhMob', 'promoterPhLand', 'promoterEmail', 'promoterWebsite', 'promoterCin', 'promoterPan', 'promoterReraId', 'projectStartDate']]
        print(f"Gurugram data processed: {len(result)} rows.")
        return result
    except Exception as e:
        print(f"Error in processing Gurugram data: {e}")
        return pd.DataFrame()

def process_panchkula_data(tables):
    try:
        print("Processing Panchkula data...")
        df = tables['panchkula']['main'].copy()
        df = df.merge(tables['panchkula']['promoter'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_promoter'))
        df = df.merge(tables['panchkula']['land'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_land'))
        df = df.merge(tables['panchkula']['project'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_project'))
        df = df.merge(tables['panchkula']['unit'], left_on='Projectid', right_on='Rerano', how='left', suffixes=('', '_unit'))
        
        df['projectReraId'] = df['Projectid']
        df['projectName'] = df['Projectname'].apply(lambda x: clean_string(capitalize_words(x)))
        df['projectName'] = df['Projectname'].str.replace('"', '', regex=False)
        df['address'] = df['Projectlocation'].apply(capitalize_words)
        df['tehsil'] = df['Tehsil'].apply(capitalize_words)
        df['district'] = df['Projectdistrict'].apply(capitalize_words)
        df['completionDate'] = pd.to_datetime(df['Registrationupto'], format='%d/%m/%Y', errors='coerce')
        df['state'] = 'Haryana'
        df['developerName'] = df['Builder'].str.strip('.').apply(capitalize_words)
        df['emailId'] = df['EmailId'].str.lower()
        df['mobileNo'] = df['Phonemobile'].apply(clean_phone)
        df['landlineNo'] = df['Phonelandline'].where(df['Phonelandline'].notna() & (df['Phonelandline'] != ''), None)
        df['cin'] = df['CinNo'].apply(clean_cin)
        df['siteLandline'] = df['SiteLandline'].where(df['SiteLandline'].notna() & (df['SiteLandline'] != ''), None)
        df['siteMobile'] = df['SiteMobile'].where(df['SiteMobile'].notna() & (df['SiteMobile'] != ''), None)
        df['siteContactPerson'] = df['ContactPerson'].where(df['ContactPerson'].notna() & (df['ContactPerson'] != ''), None).apply(capitalize_words)
        df['totalLandArea'] = (df['AreaAcres'] * 43560).round()
        df['projectArea'] = (df['Size'] * 10.7639).round()
        df['totalunits'] = df['TotalUnits'].astype(float).round()
        df['totalCarpetArea'] = (df['TotalArea'] * 10.7639).round()
        df['totalSoldUnits'] = df['Sold'].astype(float)
        df['totalunsoldUnits'] = df['Unsold'].astype(float)
        df['towerCount'] = df['Towers']
        
        df['promoterName'] = df['NameAndRegisteredAddressOfTheCompany']
        df['promoterPhMob'] = df['Phonemobile'].apply(clean_phone)
        df['promoterPhLand'] = df['Phonelandline']
        df['promoterEmail'] = df['EmailId']
        df['promoterWebsite'] = df['Website']
        df['promoterCin'] = df['CinNo'].apply(clean_cin)
        df['promoterPan'] = df['PanNo']
        df['promoterReraId'] = df['Rerano']
        
        df['completionDate'] = pd.to_datetime(df['Registrationupto'], format='%d/%m/%Y', errors='coerce').dt.date
        df['projectStartDate'] = df['Certificatenumber'].apply(extract_date)
        df['projectStartDate'] = pd.to_datetime(df['projectStartDate'], errors='coerce').dt.date
        
        result = df[['projectReraId', 'projectName', 'address', 'tehsil', 'district', 'completionDate', 'state', 'developerName', 'emailId', 'mobileNo', 'landlineNo', 'cin', 'siteLandline', 'siteMobile', 'siteContactPerson', 'totalLandArea', 'projectArea', 'totalunits', 'totalCarpetArea', 'totalSoldUnits', 'totalunsoldUnits', 'towerCount', 'promoterName', 'promoterPhMob', 'promoterPhLand', 'promoterEmail', 'promoterWebsite', 'promoterCin', 'promoterPan', 'promoterReraId', 'projectStartDate']]
        print(f"Panchkula data processed: {len(result)} rows.")
        return result
    except Exception as e:
        print(f"Error in processing Panchkula data: {e}")
        return pd.DataFrame()

def create_tmp1(guru_df, panch_df):
    try:
        print("Creating tmp1...")
        tmp1 = pd.concat([guru_df, panch_df], ignore_index=True)
        tmp1 = tmp1.drop_duplicates(subset='projectReraId', keep='first')
        tmp1 = tmp1[~tmp1['projectReraId'].str.contains('NA', na=False)]
        print(f"tmp1 created: {len(tmp1)} rows.")
        return tmp1
    except Exception as e:
        print(f"Error in creating tmp1: {e}")
        return pd.DataFrame()

def create_temp_property_type(tables):
    try:
        print("Creating temp for propertyType...")
        unit_all = pd.concat([tables['gurugram']['unit_all'], tables['panchkula']['unit_all']], ignore_index=True)
        unit_all = unit_all.sort_values(['Rerano', 'PlotApartmentType']).drop_duplicates(subset='Rerano', keep='first')
        
        def map_property_type(pt):
            if pd.isna(pt):
                return None
            pt_lower = str(pt).lower()
            if 'apart' in pt_lower and 'shop' in pt_lower:
                return 'Mixed'
            elif 'plot' in pt_lower:
                return 'Plot'
            else:
                return None
        
        unit_all['propertyType'] = unit_all['PlotApartmentType'].apply(map_property_type)
        temp = unit_all[['Rerano', 'propertyType']].rename(columns={'Rerano': 'projectReraId'})
        print(f"Temp created: {len(temp)} rows.")
        return temp
    except Exception as e:
        print(f"Error in creating temp: {e}")
        return pd.DataFrame()


def prepare_and_clean_final_df(tmp1, temp):
    try:
        print("Preparing and cleaning final DataFrame...")

        # Merge DataFrames
        final_df = tmp1.merge(temp, on='projectReraId', how='left')
        final_df['monthFy'] = datetime.now().strftime('%b-%Y')

        # === Define column groups ===
        remove_special_cols = ['projectName', 'developerName', 'siteContactPerson', 'promoterName']
        title_case_cols = ['projectName', 'address', 'tehsil', 'district', 'state', 'developerName', 'siteContactPerson', 'promoterName']
        lowercase_cols = ['emailId', 'promoterEmail', 'promoterWebsite']
        cin_cols = ['cin', 'promoterCin']
        pan_cols = ['promoterPan']

        # === Remove special characters ===
        for col in remove_special_cols:
            if col in final_df.columns:
                final_df[col] = final_df[col].apply(lambda x: re.sub(r'[^A-Za-z0-9\s]', '', str(x)) if pd.notna(x) else x)

        # === Apply .title() ===
        for col in title_case_cols:
            if col in final_df.columns:
                final_df[col] = final_df[col].apply(lambda x: str(x).title() if pd.notna(x) else x)

        # === Convert to lowercase ===
        for col in lowercase_cols:
            if col in final_df.columns:
                final_df[col] = final_df[col].apply(lambda x: str(x).lower() if pd.notna(x) else x)

        # === Clean CIN columns ===
        def clean_cin(value):
            if pd.isna(value):
                return None
            val = re.sub(r'[^A-Za-z0-9]', '', str(value).upper().strip())  # Remove everything except letters & digits
            cin_pattern = r'^[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}$'
            llpin_pattern_no_dash = r'^[A-Z]{3}\d{4}$'
            llpin_pattern_with_dash = r'^[A-Z]{3}-\d{4}$'

            # Check CIN
            if re.match(cin_pattern, val):
                return val
            # Check LLpin without dash and fix
            if re.match(llpin_pattern_no_dash, val):
                return val[:3] + '-' + val[3:]
            # Check LLpin with dash
            if re.match(llpin_pattern_with_dash, val):
                return val
            return None

        for col in cin_cols:
            if col in final_df.columns:
                final_df[col] = final_df[col].apply(clean_cin)

        # === Clean PAN columns ===
        def clean_pan(value):
            if pd.isna(value):
                return None
            val = re.sub(r'[^A-Za-z0-9]', '', str(value).upper().strip())
            pan_pattern = r'^[A-Z]{5}\d{4}[A-Z]$'
            if re.match(pan_pattern, val):
                return val
            return None

        for col in pan_cols:
            if col in final_df.columns:
                final_df[col] = final_df[col].apply(clean_pan)

        print(f"Final DataFrame ready with {len(final_df)} rows.")
        return final_df

    except Exception as e:
        print(f"Error in preparing final DataFrame: {e}")
        return pd.DataFrame()

def insert_to_target(final_df):
    try:
        table_name = 'hrReraProjectFtbl'

        dtype_dict = {
            'promoterName': String(255),
            'promoterPhMob': String(255),
            'promoterPhLand': String(255),
            'promoterEmail': String(255),
            'promoterWebsite': String(255),
            'promoterCin': String(255),
            'promoterPan': String(255),
            'promoterReraId': String(255),
            'month': String(255)
        }

        final_df.drop(columns=['cin', 'promoterReraId'], errors='ignore', inplace=True)

        with target_engine.connect() as conn:
            result = conn.execute(text(f"SHOW TABLES LIKE '{table_name}'"))
            table_exists = result.fetchone() is not None

        if table_exists:
            print(f"Table '{table_name}' exists — appending new data...")
            final_df.to_sql(table_name, target_engine, if_exists='append', index=False, dtype=dtype_dict)
            print(f"Data appended successfully to existing table '{table_name}'.")
        else:
            print(f"Table '{table_name}' not found — creating new table...")
            final_df.to_sql(table_name, target_engine, if_exists='replace', index=False, dtype=dtype_dict)
            print(f"Table '{table_name}' created and data inserted successfully.")

    except Exception as e:
        print(f"Error in inserting to target: {e}")

if __name__ == "__main__":
    tables = read_source_tables()
    if tables is None:
        print("Failed to read tables. Exiting.")
        exit()
        
    guru_df = process_gurugram_data(tables)
    panch_df = process_panchkula_data(tables)
    tmp1 = create_tmp1(guru_df, panch_df)
    temp = create_temp_property_type(tables)

    final_df = prepare_and_clean_final_df(tmp1, temp)
    insert_to_target(final_df)
