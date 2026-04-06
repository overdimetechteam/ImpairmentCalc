import pandas as pd
import xlwings as xw
from datetime import datetime
import os
import glob
import shutil
from typing import Optional, Tuple
import re
import sys
from typing import Union, List
from typing import Optional

from .portfolio_automation_xlwings import *

def main(): 
    Daily = r"C:\Users\overdime\Documents\Scheduler\Weekly and Daily\Supporting\Daily"
    csv_file = None

    # Helper function to find file by glob pattern (returns most recent if multiple matches)
    def find_file(pattern):
        matches = glob.glob(pattern)
        if not matches:
            return None
        # Return the most recently modified file if multiple matches
        return max(matches, key=os.path.getmtime)

    # File paths - all combined with Daily folder path (using wildcards for dates)
    xlsb_file = find_file(os.path.join(Daily, r"1. Portfolio_4_ECL_-*.xlsb"))
    xlsb_file_last = find_file(os.path.join(Daily, r"Input\1. Portfolio_4_ECL_-*.xlsb"))

    csv_file = find_file(os.path.join(Daily, r"Input\PORTFOLIO REPORT NEW-*.csv"))

    if csv_file is None:
        csv_file = find_file(os.path.join(Daily, r"Input\PORTFOLIO REPORT NEW-*.xlsx"))

    xlsx_dpd_file = find_file(os.path.join(Daily, r"Input\Month DPD Report New *.xlsx"))
    dpd_month_file = find_file(os.path.join(Daily, r"Input\Month DPD Report New *.xlsx"))
    output_file = None  # Will auto-generate as "Updated ECL Portfolio-<date>.xlsb"
    allconsec_path = find_file(os.path.join(Daily, r"Input\All Contracts Sector Report - Internal *.xlsx"))
    yardListPath = find_file(os.path.join(Daily, r"Input\Yard Final - *.xlsx"))
    legal_cases = find_file(os.path.join(Daily, r"Input\Litigation Report - *.xlsx"))
    excel_path_mediation = find_file(os.path.join(Daily, r"Input\Mediation Detail Report - *.xlsx"))
    excel_path_back_end = find_file(os.path.join(Daily, r"Input\Backend Due Types - Contract wise Report - Internal *.xlsx"))
    MATINT = find_file(os.path.join(Daily, r"Input\MATINT-*.csv"))
    MATCAP = find_file(os.path.join(Daily, r"Input\MATCAP-*.csv"))
    moi_adjustment = find_file(os.path.join(Daily, r"Input\Moratorium Contracts details-*.xlsx"))
    int_receivable = find_file(os.path.join(Daily, r"Input\2128-*-Final.xlsx"))
    ecl_workbook_path = find_file(os.path.join(Daily, r"2. ECL Model_*.xlsb"))
    summary_workbook_path = find_file(os.path.join(Daily, r"3. Summary_*.xlsb"))
    related_party = os.path.join(Daily, r"Input\Assetline Finance Limited - Related Party Register_All.xlsb")
    carder = find_file(os.path.join(Daily, r"Input\Cadre *.xlsx"))
    insurane_Premium = find_file(os.path.join(Daily, r"Input\Insurance Premium *.xlsx"))
    overlay_file = find_file(os.path.join(Daily, r"Input\Overlay-*.xlsx"))
    # Date to fill in Portfolio sheet column A (format: M/D/YYYY)
    date_str = datetime.today().strftime("%d/%m/%Y")

    # Check if files exist
    if xlsb_file is None or not os.path.exists(xlsb_file):
        print(f"Error: File not found - Pattern: 1. Portfolio_4_ECL_-*.xlsb in {Daily}")
        return

    if csv_file is None or not os.path.exists(csv_file):
        print(f"Error: File not found - Pattern: PORTFOLIO REPORT NEW-*.csv in {Daily}/Input")
        return

    if xlsx_dpd_file is None or not os.path.exists(xlsx_dpd_file):
        print(f"Error: File not found - Pattern: Month DPD Report New *.xlsx in {Daily}/Input")
        return

    if dpd_month_file is None or not os.path.exists(dpd_month_file):
        print(f"Error: File not found - Pattern: Month DPD Report New *.xlsx in {Daily}/Input")
        return

    if allconsec_path is None or not os.path.exists(allconsec_path):
        print(f"Error: File not found - Pattern: All Contracts Sector Report - Internal *.xlsx in {Daily}/Input")
        return

    if yardListPath is None or not os.path.exists(yardListPath):
        print(f"Error: File not found - Pattern: Yard Final - *.xlsx in {Daily}/Input")
        return

    if legal_cases is None or not os.path.exists(legal_cases):
        print(f"Error: File not found - Pattern: Litigation Report - *.xlsx in {Daily}/Input")
        return

    if excel_path_mediation is None or not os.path.exists(excel_path_mediation):
        print(f"Error: File not found - Pattern: Mediation Detail Report - *.xlsx in {Daily}/Input")
        return

    if excel_path_back_end is None or not os.path.exists(excel_path_back_end):
        print(f"Error: File not found - Pattern: Backend Due Types - Contract wise Report - Internal *.xlsx in {Daily}/Input")
        return

    if MATCAP is None or not os.path.exists(MATCAP):
        print(f"Error: File not found - Pattern: MATCAP-*.csv in {Daily}/Input")
        return

    if MATINT is None or not os.path.exists(MATINT):
        print(f"Error: File not found - Pattern: MATINT-*.csv in {Daily}/Input")
        return

    if moi_adjustment is None or not os.path.exists(moi_adjustment):
        print(f"Error: File not found - Pattern: Moratorium Contracts details-*.xlsx in {Daily}/Input")
        return

    if int_receivable is None or not os.path.exists(int_receivable):
        print(f"Error: File not found - Pattern: 2128-*-Final.xlsx in {Daily}/Input")
        return

    if insurane_Premium is None or not os.path.exists(insurane_Premium):
        print(f"Error: File not found - Pattern: Insurance Premium *.xlsx in {Daily}/Input")
        return

    if ecl_workbook_path is None or not os.path.exists(ecl_workbook_path):
        print(f"Error: File not found - Pattern: 2. ECL Model_*.xlsb in {Daily}")
        return
    # Step 1: Remove all .xlsb files from root folder at the start
    remove_xlsb_files(ROOT_FOLDER)

    # Step 2: Get the highest version date from completed_dates.txt
    target_date = get_highest_version_date(OUTPUT_BASE_FOLDER, "NBD-QF-23-C3-C10-SF-FI")
    target_date1 = get_highest_version_date(OUTPUT_BASE_FOLDER, "NBD_MF_23_C4")

    # If no date found in file, use default date format
    if target_date is None:
        today = datetime.today()
        last_month_end = (today.replace(day=1) - pd.Timedelta(days=1))
        target_date = last_month_end.strftime("%d-%m-%Y")
        print(f"Using default date: {target_date}")



    with ExcelPortfolioAutomation(xlsb_file, visible=False) as automation:
    newpffile = automation.process_complete_automation(csv_file, xlsx_dpd_file,dpd_month_file,allconsec_path,
                                            yardListPath,excel_path_mediation, legal_cases,excel_path_back_end,
                                            MATCAP,MATINT,moi_adjustment,int_receivable,insurane_Premium, output_file, date_str,xlsb_file_last)
    print("\nPortfolio Automation completed. Excel closed.")
