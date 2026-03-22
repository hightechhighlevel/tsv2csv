import patoolib
import pandas as pd
import time
import boto3
import urllib3
import http
import requests
import json
import sys
import os

# Global variables
inType = 'local'
isCompressed = False

# df = []

# process arguments
inPath = sys.argv[1]
outPath = sys.argv[2]

def write_output(df, file_type):
    if file_type == 'csv':
        df.to_csv('output.csv', index=False)
    elif file_type == 'parquet':
        df.to_parquet('output.parquet', index=False)
    else:
        raise ValueError('Invalid file type')

# check input
if 'http://' in inPath or 'https://' in inPath:
    if 'api' in inPath:
        inType = 'api'
    else:
        inType = 'http'
else:
    inType = 'local'


########################################
# if local
if inType == 'local':
    fileExtension = inPath.split('.')[-1]  # get extension
    if fileExtension in ['rar', 'zip', 'gz', 'iso', '7z']:      # if compressed file
        isCompressed = True
        # delete all files in data folder
        for file_name in os.listdir('data'):
            file_path = os.path.join('data', file_name)
            # Check if the path is a file
            if os.path.isfile(file_path):
                # Delete the file
                os.remove(file_path)

        if inPath.endswith('.rar'):
        # Extract the RAR file
            # with rarfile.RarFile(inPath, 'r') as rf:
            #     rf.extractall('data')
            patoolib.extract_archive(inPath, outdir="data")     # Extract the .rar file
            for file_name in os.listdir('data'):
                if file_name.endswith('.tsv'):  # Example: Select files with a .txt extension
                    file_path = os.path.join('data', file_name)
                    # Read the contents of the file
                    # with open(file_path, 'r') as f:
                    df = pd.read_csv(file_path, sep='\t')
                break
        elif inPath.endswith('.gz'):
        # extract from compressed file in data folder
            patoolib.extract_archive(inPath, outdir="data")     # Extract the .rar file
            for file_name in os.listdir('data'):
                if file_name.endswith('.tsv'):  # Example: Select files with a .txt extension
                    file_path = os.path.join('data', file_name)
                    # Read the contents of the file
                    # with open(file_path, 'r') as f:
                    df = pd.read_csv(file_path, sep='\t')
                break
    else:
        isCompressed = False
        # Read the TSV file into a DataFrame
        df = pd.read_csv(inPath, sep='\t')

#########################################
# if api
http = urllib3.PoolManager()
# url = 'http://makeup-api.herokuapp.com/api/v1/products.json?brand=maybelline'
if inType == 'api':
    response = http.request('GET', inPath)

    data=[]
    if response.status == 200:
        data = json.loads(response.data)
        # # Convert the JSON data to a DataFrame
        df = pd.DataFrame(data)
        # df = pd.read_json(data)
        # print('++++++++++++', data)
    else:
        print(f"Failed to fetch data. Status code: {response.status}")

#########################################
# if http
# httpUrl = 'https://datasets.imdbws.com/title.basics.tsv.gz'
if inType == 'http':
    downloadedFilename = inPath.split('/')[-1]
    response = requests.get(inPath)
    with open(downloadedFilename, 'wb') as file:
        file.write(response.content)
    # print('--------', downloadedFilename)

    fileExtension = downloadedFilename.split('.')[-1]  # get extension
    if fileExtension in ['rar', 'zip', 'gz', 'iso', '7z']:      # if compressed file
        isCompressed = True
        # delete all files in data folder
        for file_name in os.listdir('data'):
            file_path = os.path.join('data', file_name)
            # Check if the path is a file
            if os.path.isfile(file_path):
                # Delete the file
                os.remove(file_path)

        if downloadedFilename.endswith('.rar'):
        # Extract the RAR file
            # with rarfile.RarFile(inPath, 'r') as rf:
            #     rf.extractall('data')
            patoolib.extract_archive(downloadedFilename, outdir="data")     # Extract the .rar file
            for file_name in os.listdir('data'):
                if file_name.endswith('.tsv'):  # Example: Select files with a .txt extension
                    file_path = os.path.join('data', file_name)
                    # Read the contents of the file
                    # with open(file_path, 'r') as f:
                    df = pd.read_csv(file_path, sep='\t')
                break
        elif downloadedFilename.endswith('.gz'):
        # extract from compressed file in data folder
            patoolib.extract_archive(downloadedFilename, outdir="data")     # Extract the .rar file
            for file_name in os.listdir('data'):
                if file_name.endswith('.tsv'):  # Example: Select files with a .txt extension
                    file_path = os.path.join('data', file_name)
                    # Read the contents of the file
                    # with open(file_path, 'r') as f:
                    df = pd.read_csv(file_path, sep='\t')
                break
    else:
        isCompressed = False
        # Read the TSV file into a DataFrame
        df = pd.read_csv(downloadedFilename, sep='\t')

start_time = time.time()

# Drop rows with missing values
df_cleaned = df.dropna()

# Drop duplicate rows
# df_cleaned = df.drop_duplicates()

# Fill missing values with a constant
df = df.fillna('none')

end_time = time.time()
duration = end_time - start_time
print(f"Program duration: {duration} seconds")

# Write the cleaned and transformed data to a CSV file
if os.path.exists(outPath):
    # Delete the file
    os.remove(outPath)
df.to_csv(outPath, index=False)