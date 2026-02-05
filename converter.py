# last updated: 05-02-2026
# converts BML bank statement pdf to csv

# TODO:
# optomize performance (use list comprehgenssion + multiprcoesscing)
# error handling
# build gui

import pdfplumber
import time
import csv
import re
# import base64
# import io

def get_name(text): # 1.04 sec to run for 950 rows
    # take name from only these types: transfer credit, transfer debit, favara credit, favara debit
    text = re.sub(r"MADVIPS\d{14}[0-9a-f]{11}", "", text)

    for r in ["[A-Za-z0-9]+\\\\[A-Za-z0-9]+", "[A-Za-z]+[0-9]+", "([A-Za-z0-9]+(-[A-Za-z0-9]+)+)", "[0-9]+"]:
        text = re.sub(r, "", text)

    for word in ["Internet Banking", "Internet", "Banking", "-", "MIB"]:
        text = text.replace(word, "")

    return " ".join(text.split())

def extract_data(input_file: str) -> list:
    print(f"extract_data called with: {input_file}")
    print(f"PDF type: {type(input_file)}")
    start_time = time.perf_counter()
    rows = []

    # very inefficient and fragile data handling but whatever it works (i think)
    with pdfplumber.open(input_file) as pdf:
        page_count = 0
        while page_count < len(pdf.pages):
            print(f"converting page: {page_count + 1}")

            page = pdf.pages[page_count]
            words = page.extract_words(use_text_flow=True, keep_blank_chars=False)
            row = {
                "posting_date": "",
                "transfer_type": "",
                "particulars": "",
                "name": "",
                "value_date": "",
                "debit": "",
                "credit": "",
                "balance": "",
            }
            row_positions = [] # store the top position of each row
            past_posting_date_pos = False # if we have looped past the "Posting Date" header row
            row_count = 0
            
            # temp vars to build final string
            transfer_type_temp = [] 
            particulars_temp = []

            for w in words:
                if (w["x0"] >= 57 and w["x1"] <= 100) and past_posting_date_pos:
                    if row["posting_date"]:
                        row["transfer_type"] = " ".join(transfer_type_temp)
                        row["particulars"] = " ".join(particulars_temp)

                        if row["transfer_type"] in ["Transfer Credit", "Transfer Debit", "Favara Credit", "Favara Debit"]:
                            row["name"] = get_name(row["particulars"])

                        row["particulars"] = row["transfer_type"] + " " + row["particulars"]

                        # print(f"ROW ADDED: {row}")

                        rows.append(row.copy())
                        row = {
                            "posting_date": "",
                            "transfer_type": "",
                            "particulars": "",
                            "name": "",
                            "value_date": "",
                            "debit": "",
                            "credit": "",
                            "balance": "",
                        }
                        particulars_temp = []
                        transfer_type_temp = []

                    row_count += 1
                    # print(f'{row_count} - top:{w["top"]}, bottom:{w["bottom"]}     text:{w["text"]}')
                    # print(f'     x0: {w["x0"]}, x1: {w["x1"]}')
                    row_positions.append((w["top"], w["bottom"]))

                if row_positions:
                    if (w["top"] <= row_positions[-1][0] and w["bottom"] >= row_positions[-1][1]):

                        if (w["x0"] >= 57 and w["x1"] <= 100):
                            row["posting_date"] = w["text"]

                        if (w["x0"] >= 125 and w["x1"] <= 290):
                            transfer_type_temp.append(w["text"])

                        if (w["x0"] >= 300 and w["x1"] <= 360):
                            row["value_date"] = w["text"]

                        if (w["x0"] >= 390 and w["x1"] <= 425):
                            row["debit"] = w["text"]

                        if (w["x0"] >= 430 and w["x1"] <= 484):
                            row["credit"] = w["text"]
                            # print(f'cr: text:{w["text"]}')

                        if (w["x0"] >= 485 and w["x1"] <= 540):
                            row["balance"] = w["text"]

                    elif (w["top"] > row_positions[-1][1] and w["bottom"] < 800) and (w["x0"] >= 125 and w["x1"] <= 290):
                        particulars_temp.append(w["text"])
                            
                if w["text"] == "Posting":
                    past_posting_date_pos = True

            # to catch the last row in page
            row["transfer_type"] = " ".join(transfer_type_temp)
            row["particulars"] = " ".join(particulars_temp)

            if row["transfer_type"] in ["Transfer Credit", "Transfer Debit", "Favara Credit", "Favara Debit"]:
                row["name"] = get_name(row["particulars"])

            row["particulars"] = row["transfer_type"] + " " + row["particulars"]

            rows.append(row.copy())
            row = {
                "posting_date": "",
                "transfer_type": "",
                "particulars": "",
                "name": "",
                "value_date": "",
                "debit": "",
                "credit": "",
                "balance": "",
            }
            particulars_temp = []
            transfer_type_temp = []

            page_count += 1

    end_time = time.perf_counter()
    print(f"\n\nTotal Time taken: {(end_time - start_time):.4f}s")

    return rows

def write_csv(output_file: str, rows: list):
    with open(output_file, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerows([["Posting Date", "Particulars", "", "", "Value Date", "Debit", "Credit", "Balance"]])
        
        for r in rows:
            writer.writerow([
                r["posting_date"], r["transfer_type"], r["particulars"], r["name"], 
                r["value_date"], r["debit"], r["credit"], r["balance"]
            ])

