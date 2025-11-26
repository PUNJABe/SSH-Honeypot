# Import library dependencies.
import pandas as pd
import re
import requests

# This file parses the various log files. The log files have different "formats" or information provided, so needed to create unique parsers for each.
# Each of these parsers takes the log file, gathers the specific information provided in the log, then returns the data in columns/rows Pandas dataframe type.

# Parser for the creds file. Returns IP Address, Username, Password.
def parse_creds_audits_log(creds_audits_log_file):
    data = []

    with open(creds_audits_log_file, 'r') as file:
        for line in file:
            parts = line.strip().split(', ')
            ip_address  = parts[0]
            username = parts[1]
            password = parts[2]
            data.append([ip_address, username, password])

    df = pd.DataFrame(data, columns=["ip_address", "username", "password"])
    return df

# Parser for commands entered during SSH session.
# ...existing code...

def parse_cmd_audits_log(cmd_audits_log_file):
    data = []
    with open(cmd_audits_log_file, 'r') as file:
        for line in file:
            pattern = re.compile(r"Command b'([^']*)'executed by (\d+\.\d+\.\d+\.\d+)")
            match = pattern.search(line)
            if match:
                command, ip = match.groups()
                data.append({'ip_address': ip, 'command': command})
    df = pd.DataFrame(data, columns=["ip_address", "command"])
    return df

# ...existing code...

# Calculator to generate top 10 values from a dataframe. Supply a column name, counts how often each value occurs, stores in "count" column, then return dataframe with value/count.
# ...existing code...

def top_10_calculator(dataframe, column):
    if column not in dataframe.columns:
        raise ValueError(f"column '{column}' not found in DataFrame. Available columns: {list(dataframe.columns)}")
    top_10_df = dataframe[column].value_counts().reset_index().head(10)
    top_10_df.columns = [column, "count"]
    return top_10_df

# ...existing code...

# Takes an IP address as string type, uses the Cleantalk API to look up IP Geolocation.
# ...existing code...

def get_country_code(ip):
    data_list = []
    url = f"https://api.cleantalk.org/?method_name=ip_info&ip={ip}"
    try:
        response = requests.get(url)
        api_data = response.json()
        if response.status_code == 200:
            data = response.json()
            ip_data = data.get('data', {})
            country_info = ip_data.get(ip, {})
            data_list.append({'ip_address': ip, 'country_code': country_info.get('country_code')})
        elif response.status_code == 429:
            print(api_data["error_message"])
            print(f"[!] CleanTalk IP->Geolocation Rate Limited Exceeded.\n Please wait 60 seconds or turn Country=False (default).\n {response.status_code}")
        else:
            print(f"[!] Error: Unable to retrieve data for IP {ip}. Status code: {response.status_code}")
    except requests.RequestException as e:
        print(f"[!] Request failed: {e}")

    return data_list

def ip_to_country_code(dataframe):
    data = []
    for ip in dataframe['ip_address']:
        get_country = get_country_code(ip)
        if get_country and get_country[0].get("country_code") is not None:
            parse_get_country = get_country[0]["country_code"]
        else:
            parse_get_country = None
        data.append({"ip_address": ip, "country_code": parse_get_country})
    df = pd.DataFrame(data)
    return df
# ...existing code...