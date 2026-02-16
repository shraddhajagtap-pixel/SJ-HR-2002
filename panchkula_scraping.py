import requests
import base64
from bs4 import BeautifulSoup
import pandas as pd
import re
from sqlalchemy import *
from datetime import datetime
from urllib.parse import quote

current_date = datetime.now()
current_month = current_date.strftime('%b')
current_year = current_date.year

#engine = create_engine("mysql://rahul:%s@192.168.0.7:3306/haryana_rera" % quote("Rahul@$2504"))
engine = create_engine("mysql://Shraddha:%s@localhost:3306/haryana_rera" % quote("Smart@2025"))

def rename_columns(input_df):
    original_columns = list(input_df.columns)
    def to_camel_case(text):
        text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        words = text.split()
        return ''.join(word.capitalize() for word in words)
    new_columns = [to_camel_case(col) for col in original_columns]
    return dict(zip(original_columns, new_columns))

def clean_and_convert(value, to_type=float):
    try:
        # Remove commas if any and convert to desired type
        return to_type(value.replace(',', '').strip()) if value.strip() else 0
    except ValueError:
        return 0


url = "https://haryanarera.gov.in/admincontrol/registered_projects/1"

headers = {
  'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
  'Accept-Language': 'en-US,en;q=0.9',
  'Cache-Control': 'no-cache',
  'Connection': 'keep-alive',
  'Pragma': 'no-cache',
  'Referer': 'https://www.google.com/',
  'Sec-Fetch-Dest': 'document',
  'Sec-Fetch-Mode': 'navigate',
  'Sec-Fetch-Site': 'cross-site',
  'Sec-Fetch-User': '?1',
  'Upgrade-Insecure-Requests': '1',
  'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
  'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
  'sec-ch-ua-mobile': '?0',
  'sec-ch-ua-platform': '"Windows"',
  # 'Cookie': '162.120.184.10=162.120.184.10; ci_session=GUOgMZWFp3gDafo3VTZ09`tMcWQIfb6%2BIYGh9YLw0rYv5A9oa0lwcw%2F1VKn2hqBfiKjh0Ae8xmp0Pk6Snmsqx4avGMGwJmUt1L7Q8NFa6amgPsn3AoAwS0GHmvC5csaRj64EXee2yJYKjQqxelryez%2BVpr3UAem7qovtdfYTx0Q7VJSs9edrPRUS7V6jzxyg565U3K4z9fo%2Bj9FQa0l%2Bf50AcIfc2wi1mhFc7930vRriDuxYm1SfJyK0vyIv0f6GCgI4QiiD5phbp%2BosR%2FG6CA%2FhchVxfuUOTPeXMo03hrzRFGa0ji6BnSIhK%2Fm4MvSEQJY91gl1IahbrIIqbOdYohH9wwuE%2B00u87v0ucyvoQEFg5bUrmSCHsF%2F6LXvRuCzWGWEitPKl7w1g092auLd7RgBo4OHiVh2QgwWWdncBWNqd%2FPdSdd8zXKETVDZM9uPuK6kY6CEaYZkJ1PWLju2VMw%3D%3D'
}

response = requests.request("GET", url, headers=headers)
main_soup = BeautifulSoup(response.text, 'html.parser')

rows = main_soup.find_all('tr')

all_data = []

try:
    for row in rows:
        cells = row.find_all('td')
        if len(cells) < 10:
            continue

        serial_no = cells[0].get_text(strip=True)
        reg_cert_num = cells[1].get_text(strip=True)
        project_id = cells[2].get_text(strip=True)
        project_name = cells[3].get_text(strip=True)
        builder = cells[4].get_text(strip=True)
        project_location = cells[5].get_text(" ", strip=True)
        project_district = cells[6].get_text(strip=True)
        registered_with = cells[7].get_text(strip=True)

        details_cell = cells[8]
        details_text = details_cell.get_text(strip=True)
        details_link = details_cell.find('a')
        details_url = details_link['href'] if details_link and details_link.has_attr('href') else ''

        reg_upto = cells[9].get_text(strip=True)

        all_data.append([
            serial_no,
            reg_cert_num,
            project_id,
            project_name,
            builder,
            project_location,
            project_district,
            registered_with,
            details_text,
            details_url,
            reg_upto,
        ])

    columns = [
        "SerialNo.",
        "Certificate_number",
        "ProjectId",
        "ProjectName",
        "Builder",
        "ProjectLocation",
        "ProjectDistrict",
        "RegisteredWith",
        "DetailsofProject(Form A-H)",
        "DetailsUrl",
        "RegistrationUpto"
    ]

    main_df = pd.DataFrame(all_data, columns=columns)
    main_df['Pagebase64'] = None
        

except Exception as e:
    print(f"Unexpected error for Basic project : {e}")

    #===================================================== View Details =====================================================#

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'en-US,en;q=0.9',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'Pragma': 'no-cache',
    'Referer': 'https://haryanarera.gov.in/admincontrol/registered_projects/2',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-User': '?1',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
    'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
}

for index, row in main_df.iterrows():
    url = row['DetailsUrl']
    project_id = row['ProjectId']
    
    if not url.startswith('http'):
        url = 'https://haryanarera.gov.in' + url
    
    print(f"\n Processing [{index+1}/{len(main_df)}]: {url}")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"Failed to fetch {url} (status code {response.status_code})")
            continue

        html_text = response.text
        encoded_html = base64.b64encode(html_text.encode('utf-8')).decode('utf-8')
        
        # Save the encoded HTML to the DataFrame
        #main_df.at[index, 'Pagebase64'] = encoded_html

        main_df['Month']= current_month
        main_df['Year']= current_year

        dict_of_renamed_columns = rename_columns(main_df)
        main_df.rename(columns=dict_of_renamed_columns, inplace=True)

        soup = BeautifulSoup(response.text, 'html.parser')
    #===================================================== Promoters =====================================================#
        try:
            labels = {
                "Name and registered address of the company": "Name and registered address of the company",
                "Phone(Landline)": "Phone(Landline)",
                "Phone(Mobile)": "Phone(Mobile)",
                "Email ID": "Email ID",
                "Website": "Website",
                "Pan No.": "Pan No.",
                "CIN No.": "CIN No."
            }
            
            data = {}
            
            company_name = None
            company_address = None
            
            for key, partial_label in labels.items():
                matched_label = None
                for label_tag in soup.find_all("label"):
                    label_text = label_tag.get_text(separator=' ', strip=True)
                    if partial_label in label_text:
                        matched_label = label_tag
                        break
            
                if matched_label:
                    label_td = matched_label.parent
                    tr = label_td.parent
                    tds = tr.find_all('td')
                    label_td_index = next((i for i, td in enumerate(tds) if td == label_td), None)
                    value = None
            
                    if label_td_index is not None:
                        if partial_label == "Name and registered address of the company":
                            if label_td_index + 2 < len(tds):
                                company_name = tds[label_td_index + 2].get_text(separator=' ', strip=True)
                        else:
                            if label_td_index + 1 < len(tds):
                                value = tds[label_td_index + 1].get_text(separator=' ', strip=True)
                            data[key] = value
                else:
                    data[key] = None
            
            
            address_label = soup.find("label", string=None)
            if address_label and address_label.get_text(strip=True) == "(Annex a copy in Folder A)":
                address_td = address_label.parent
                tr = address_td.parent
                tds = tr.find_all("td")
                if len(tds) >= 3:
                    company_address = tds[2].get_text(separator=' ', strip=True)
            
            
            full_company_info = ' '.join(filter(None, [company_name, company_address]))
            data["Name and registered address of the company"] = full_company_info.strip()
            
            promoter_df = pd.DataFrame([data])
            promoter_df["ReraNo"] = project_id
            promoter_df['Month']= current_month
            promoter_df['Year']= current_year
            
            dict_of_renamed_columns = rename_columns(promoter_df)
            promoter_df.rename(columns=dict_of_renamed_columns, inplace=True)
                
            promoter_df.to_sql('tbl_panchkula_rera_promoter_details', con=engine, index=False, if_exists='append')
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching promoter {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for promoter project {project_id}: {e}")
        
    #===================================================== Members =====================================================#
        try:    
            roles = {
                "Managing Director/HOD/CEO:": "Managing Director/HOD/CEO",
                "Director 1:": "Director 1",
                "Director 2:": "Director 2",
                "Authorised reprsentative for correspondance with Authority:": "Authorised Representative"
            }
            
            people_data = []
            
            text = soup.get_text(separator='\n', strip=True)
            
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            text_blob = "\n".join(lines)
            
            for label, role in roles.items():
                pattern = rf"{re.escape(label)}(.*?)(?=\n\d+\.|$)"
                match = re.search(pattern, text_blob, re.DOTALL)
                if match:
                    section = match.group(1)
            
                    name = re.search(r'Name\s*:\s*(.+)', section)
                    address = re.search(r'Residential Address\s*:\s*(.+)', section)
                    landline = re.search(r'Phone \(landline\)\s*([\d]+)', section)
                    mobile = re.search(r'Phone \(Mobile\)\s*([\d]+)', section)
                    email = re.search(r'Email ID\s*([^\s]+@[^\s]+)', section)
                    pan = re.search(r'PAN No\.\s*([A-Z0-9X]+)', section)
            
                    person = {
                        "Role": role,
                        "Name": name.group(1).strip() if name else None,
                        "Address": address.group(1).strip() if address else None,
                        "Landline": landline.group(1).strip() if landline else None,
                        "Mobile": mobile.group(1).strip() if mobile else None,
                        "Email": email.group(1).strip() if email else None,
                        "PAN No.": pan.group(1).strip() if pan else None
                    }
            
                    people_data.append(person)
            
            member_df = pd.DataFrame(people_data)
            member_df["ReraNo"] = project_id
            member_df['Month']= current_month
            member_df['Year']= current_year
            
            dict_of_renamed_columns = rename_columns(member_df)
            member_df.rename(columns=dict_of_renamed_columns, inplace=True)
                
            member_df.to_sql('tbl_panchkula_rera_member_details', con=engine, index=False, if_exists='append')
        except requests.exceptions.RequestException as e:
            print(f"Error fetching member {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for member project {project_id}: {e}")
    #===================================================== Project =====================================================#
        try:    
            data = {
                "Project Name": None,
                "Site Address": None,
                "Tehsil": None,
                "District": None,
                "Site Landline": None,
                "Site Mobile": None,
                "Site Email": None,
                "Contact Person": None,
                "Contact Landline": None,
                "Contact Mobile": None,
                "Contact Email": None,
            }
            
            current_section = None
            
            for tr in soup.find_all("tr"):
                tds = tr.find_all("td")
                if not tds:
                    continue
            
                text = tr.get_text(separator=" ", strip=True)
            
                if "3. Contact details of the site office" in text:
                    current_section = "site_office"
                    continue
                elif "4. Contact person at the site office" in text:
                    current_section = "contact_person"
                    continue
            
                if len(tds) == 3 and tds[0].get_text(strip=True) != "":
                    label = tds[0].get_text(strip=True)
                    value_tag = tds[2].find("b")
                    value = value_tag.get_text(strip=True) if value_tag else tds[2].get_text(strip=True)
            
                    if label == "1. Name of the project":
                        data["Project Name"] = value
                    elif label.startswith("2. Address of the site of the project"):
                        data["Site Address"] = value
            
                elif len(tds) == 3 and tds[0].get_text(strip=True) == "":
                    label = tds[1].get_text(strip=True)
                    value_tag = tds[2].find("b")
                    value = value_tag.get_text(strip=True) if value_tag else tds[2].get_text(strip=True)
            
                    if label == "Tehsil":
                        data["Tehsil"] = value
                    elif label == "District":
                        data["District"] = value
                    elif label == "Phone(Landline)":
                        if current_section == "site_office":
                            data["Site Landline"] = value
                        elif current_section == "contact_person":
                            data["Contact Landline"] = value
                    elif label == "Phone(Mobile)":
                        mobile = value.split()[0]
                        if current_section == "site_office":
                            data["Site Mobile"] = mobile
                        elif current_section == "contact_person":
                            data["Contact Mobile"] = mobile
                    elif label == "Email":
                        if current_section == "site_office":
                            data["Site Email"] = value
                        elif current_section == "contact_person":
                            data["Contact Email"] = value
                    elif label == "Name" and current_section == "contact_person":
                        data["Contact Person"] = value
            
            project_df = pd.DataFrame([data])
            project_df["ReraNo"] = project_id
            project_df['Month']= current_month
            project_df['Year']= current_year
            
            dict_of_renamed_columns = rename_columns(project_df)
            project_df.rename(columns=dict_of_renamed_columns, inplace=True)
                
            project_df.to_sql('tbl_panchkula_rera_project_details', con=engine, index=False, if_exists='append')

        except requests.exceptions.RequestException as e:
            print(f"Error fetching member {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for member project {project_id}: {e}")
    #===================================================== Licencess(Inveasters) =====================================================#
        try:    
            rows = soup.find_all("tr")
            
            licensees = []
            for row in rows:
                tds = row.find_all("td")
                if len(tds) == 3:
                    # Check if first td has Licensee label
                    first_td_text = tds[0].get_text(strip=True)
                    if first_td_text.startswith("Licensee"):
                        licensee_number = first_td_text
                        name_tag = tds[1].find("b")
                        address_tag = tds[2].find("b")
                        name = name_tag.get_text(strip=True) if name_tag else ""
                        address = address_tag.get_text(strip=True) if address_tag else ""
                        licensees.append({
                            "Licensee": licensee_number,
                            "Name": name,
                            "Address": address
                        })
            
            df_licensees = pd.DataFrame(licensees)
            df_licensees["ReraNo"] = project_id
            df_licensees['Month']= current_month
            df_licensees['Year']= current_year
            
            dict_of_renamed_columns = rename_columns(df_licensees)
            df_licensees.rename(columns=dict_of_renamed_columns, inplace=True)
                
            df_licensees.to_sql('tbl_panchkula_rera_invester_details', con=engine, index=False, if_exists='append')

        except requests.exceptions.RequestException as e:
            print(f"Error fetching invester {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for invester project {project_id}: {e}")
    #===================================================== Total Area =====================================================#
        try:    
            land_usage_data = []
            total_area = None
            
            for table in soup.find_all('table'):
                rows = table.find_all('tr')
            
                if not rows or "land area under usage" not in rows[0].get_text(strip=True).lower():
                    continue
            
                for row in rows[1:]:
                    cols = row.find_all('td')
                    if not cols:
                        continue
                        
                    if 'total' in cols[0].get_text(strip=True).lower():
                        total_area = cols[-1].get_text(strip=True)
                        continue
            
                    if len(cols) >= 3:
                        land_usage_data.append({
                            "Sr. No.": cols[0].get_text(strip=True),
                            "Land Usage": cols[1].get_text(strip=True),
                            "Area (Acres)": float(cols[2].get_text(strip=True))
                        })
            
                break 
            if total_area is not None:
                land_usage_data.append({
                    "Sr. No.": "13",
                    "Land Usage": "Total",
                    "Area (Acres)": float(total_area)
                })
            
            land_usage_df = pd.DataFrame(land_usage_data)
            land_usage_df["ReraNo"] = project_id
            land_usage_df['Month']= current_month
            land_usage_df['Year']= current_year
            
            dict_of_renamed_columns = rename_columns(land_usage_df)
            land_usage_df.rename(columns=dict_of_renamed_columns, inplace=True)
                
            land_usage_df.to_sql('tbl_panchkula_rera_land_details', con=engine, index=False, if_exists='append')

        except requests.exceptions.RequestException as e:
            print(f"Error fetching invester {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for invester project {project_id}: {e}")
    #===================================================== Unit Details =====================================================#
        try:
            columns = [
                "Sr. No.",
                "Plot/ apartment type",
                "Size of the plot/carpet area of the apartments",
                "Total number of plots/apartments in the project",
                "Total size of the plots/carpet area of the apartments",
                "Plots/apartments booked/ sold upto the date of application",
                "Yet to be sold/ booked",
                "No. of towers to be/ being constructed for booked apartments"
            ]

            data = []

            for table in soup.find_all("table"):
                rows = table.find_all("tr")
                if len(rows) > 1 and "Plot/ apartment type" in rows[0].get_text():
                    for row in rows[1:]:
                        cols = row.find_all("td")
                        if len(cols) >= 8:
                            sr_no_text = cols[0].get_text(strip=True)
                            if sr_no_text.lower() == "total":
                                continue
                            try:
                                sr_no = int(sr_no_text)
                            except ValueError:
                                print(f"Skipping row due to invalid Sr. No.: '{sr_no_text}'")
                                continue
                            data.append({
                                "Sr. No.": sr_no,
                                "Plot/ apartment type": cols[1].get_text(strip=True),
                                "Size": clean_and_convert(cols[2].get_text(strip=True)),
                                "Total Units": clean_and_convert(cols[3].get_text(strip=True), int),
                                "Total Area": clean_and_convert(cols[4].get_text(strip=True)),
                                "Sold": clean_and_convert(cols[5].get_text(strip=True), int),
                                "Unsold": clean_and_convert(cols[6].get_text(strip=True), int),
                                "Towers": clean_and_convert(cols[7].get_text(strip=True), int)
                            })
                    break

            df = pd.DataFrame(data)

            if df.empty:
                print(f"No unit details found for project {project_id}")
                continue

            total_row = {
                "Sr. No.": df["Sr. No."].max() + 1,
                "Plot/ apartment type": "Total",
                "Size": df["Size"].sum(),
                "Total Units": df["Total Units"].sum(),
                "Total Area": df["Total Area"].sum(),
                "Sold": df["Sold"].sum(),
                "Unsold": df["Unsold"].sum(),
                "Towers": df["Towers"].sum()
            }

            df_unit = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)

            df_unit["ReraNo"] = project_id
            df_unit['Month'] = current_month
            df_unit['Year'] = current_year

            dict_of_renamed_columns = rename_columns(df_unit)
            df_unit.rename(columns=dict_of_renamed_columns, inplace=True)

            df_unit.to_sql('tbl_panchkula_rera_unit_details', con=engine, index=False, if_exists='append')

        except requests.exceptions.RequestException as e:
            print(f"Error fetching invester {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for invester project {project_id}: {e}")
    #===================================================== Amanities Details =====================================================#
        try:
            columns = [
                "Facility",
                "Agency",
                "Approval Taken"
            ]
            
            data = []
            
            for table in soup.find_all("table"):
                rows = table.find_all("tr")
                # Check header contains 'Facility' and 'Agency' or similar
                header_text = rows[0].get_text(strip=True).upper()
                if "FACILITY" in header_text and "AGENCY" in header_text:
                    for row in rows[1:]:
                        cols = row.find_all("td")
                        if len(cols) >= 3:
                            data.append({
                                "Facility": cols[0].get_text(strip=True),
                                "Agency": cols[1].get_text(strip=True),
                                "Approval Taken": cols[2].get_text(strip=True)
                            })
                    break
            
            df_amanities = pd.DataFrame(data)
            df_amanities["ReraNo"] = project_id
            df_amanities['Month']= current_month
            df_amanities['Year']= current_year
            
            dict_of_renamed_columns = rename_columns(df_amanities)
            df_amanities.rename(columns=dict_of_renamed_columns, inplace=True)
            df_amanities.to_sql('tbl_panchkula_rera_amanitites_details', con=engine, index=False, if_exists='append')

        except requests.exceptions.RequestException as e:
            print(f"Error fetching amanitites {url}: {e}")
        except Exception as e:
            print(f"Unexpected error for amanitites project {project_id}: {e}")

    except Exception as e:
        print(f" Error processing {project_id}: {e}")

main_df.to_sql('tbl_panchkula_rera_main_details', con=engine, index=False, if_exists='append')