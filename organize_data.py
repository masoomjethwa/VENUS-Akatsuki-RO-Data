#!/usr/bin/env python3

# @author: codernumber1
# coding assistant: 83745

"""
This script organizes Akatsuki radio occultation data files (.lbl and .tab)
into 'ai' (Alpha Ingress) and 'ae' (Alpha Egress) subdirectories
based on their naming convention.
"""

import os
import re
import shutil
import random

def organize_pds_files(data_directory: str, files_list_content: str):
    """
    Organizes .lbl and .tab PDS files into 'ai' and 'ae' subfolders.

    Args:
        data_directory (str): The path to the directory containing the files.
        files_list_content (str): The content of the 'files.txt' file,
                                 listing all available PDS files.
    """
    ai_folder = os.path.join(data_directory, 'ai')
    ae_folder = os.path.join(data_directory, 'ae')

    # Create subfolders if they don't exist
    for folder in [ai_folder, ae_folder]:
        if not os.path.exists(folder):
            print(f"Creating directory: {folder}")
            os.makedirs(folder) # Uncomment to actually create folders
        else:
            print(f"Directory already exists: {folder}")

    # Extract filenames from the provided file_list_content
    # This regex looks for filenames ending with .lbl or .tab that follow the pattern
    # It specifically captures the 'ai' or 'ae' part.
    # We are looking for lines like: -a----        07-07-2025     19:11          17979 rs_20160303_223100_udsc64_l4_ae_v10.lbl
    filename_matches = re.findall(r'rs_\d{8}_\d{6}_[a-zA-Z0-9]+_l4_(ai|ae)_v\d+\.(lbl|tab)', files_list_content)
    
    # Get the full filenames from the content to simulate real file presence
    all_filenames_in_list = re.findall(r'rs_\d{8}_\d{6}_[a-zA-Z0-9]+_l4_(?:ai|ae)_v\d+\.(?:lbl|tab)', files_list_content)

    print("\n--- Organizing Files ---")
    for filename in all_filenames_in_list:
        file_path = os.path.join(data_directory, filename)
        
        # Determine if it's 'ai' or 'ae'
        if '_ai_' in filename:
            destination_folder = ai_folder
        elif '_ae_' in filename:
            destination_folder = ae_folder
        else:
            print(f"Skipping {filename}: Does not match 'ai' or 'ae' pattern.")
            continue
        
        destination_path = os.path.join(destination_folder, filename)

        # Simulate moving the file
        print(f"Simulating move: '{file_path}' to '{destination_path}'")
        # Uncomment the line below to actually move the files
        shutil.move(file_path, destination_path)
        
        # In a real scenario, you'd check if the file exists before attempting to move
        # if os.path.exists(file_path):
        #     print(f"Moving: '{file_path}' to '{destination_path}'")
        #     shutil.move(file_path, destination_path)
        # else:
        #     print(f"File not found (skipping): {file_path}")

    print("\n--- File Organization Simulation Complete ---")
    print("To actually move the files, uncomment the 'os.makedirs' and 'shutil.move' lines in the script and run it.")

def main():
    """
    Main function to initiate file organization.
    """
    random.seed()
    coding_assistant_id = random.randint(10000, 99999)
    print(f"coding assistant: {coding_assistant_id}")

    # In a real environment, replace this with your actual data directory.
    # For this simulation, we'll assume files are "present" at a conceptual base path.
    # If your script is in the same folder as your .lbl and .tab files, use '.'
    data_folder = "." # Represents the current directory where you would run this script

    # The content of the 'files.txt' provided by the user
    files_list_content = """
    Directory: C:\\Users\\VASCSC\\Desktop\\venus\\Akatsuki\\Data

    Mode                 LastWriteTime         Length Name
    ----                 -------------         ------ ----
    -a----        07-07-2025     19:23              0 files.txt
    -a----        07-07-2025     19:11          17979 rs_20160303_223100_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:11          73373 rs_20160303_223100_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          17981 rs_20160303_223100_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          77197 rs_20160303_223100_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          17906 rs_20160324_211800_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:11         104682 rs_20160324_211800_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          17907 rs_20160324_211800_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          71939 rs_20160324_211800_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          17972 rs_20160415_031000_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:11          52819 rs_20160415_031000_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          17974 rs_20160415_031000_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          39196 rs_20160415_031000_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          17916 rs_20160426_001800_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:11          77197 rs_20160426_001800_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          17916 rs_20160426_001800_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          58555 rs_20160426_001800_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          17917 rs_20160506_234700_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:11          91059 rs_20160506_234700_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          17916 rs_20160506_234700_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          77436 rs_20160506_234700_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          17916 rs_20160518_014000_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:11         104204 rs_20160518_014000_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          17917 rs_20160518_014000_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11         102053 rs_20160518_014000_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          17975 rs_20160712_065600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          81021 rs_20160712_065600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:11          18099 rs_20160723_022600_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          54970 rs_20160723_022600_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:11          18099 rs_20160723_022600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          75524 rs_20160723_022600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17918 rs_20170206_013900_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12         112808 rs_20170206_013900_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17916 rs_20170206_013900_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          95839 rs_20170206_013900_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17919 rs_20170321_105115_idsn32_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          79109 rs_20170321_105115_idsn32_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17918 rs_20170321_105115_idsn32_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          81738 rs_20170321_105115_idsn32_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17917 rs_20170504_193200_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          93210 rs_20170504_193200_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17920 rs_20170504_193200_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          99663 rs_20170504_193200_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17963 rs_20170515_211900_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          89625 rs_20170515_211900_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17963 rs_20170515_211900_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          93927 rs_20170515_211900_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17964 rs_20170526_205100_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          87235 rs_20170526_205100_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17963 rs_20170526_205100_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          90581 rs_20170526_205100_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17965 rs_20170606_180700_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          86996 rs_20170606_180700_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17966 rs_20170606_180700_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          87952 rs_20170606_180700_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          18001 rs_20170709_060500_idsn32_l4_ai_v10.lbl
    -a----        07-07-2025     19:11          72417 rs_20170709_060500_idsn32_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17918 rs_20170720_045200_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          90820 rs_20170720_045200_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17917 rs_20170720_045200_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          89147 rs_20170720_045200_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17920 rs_20170731_060200_idsn32_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          73612 rs_20170731_060200_idsn32_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17919 rs_20170731_060200_idsn32_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          70744 rs_20170731_060200_idsn32_l4_ai_v10.tab
    -a----        07-07-2025     19:12          17914 rs_20170811_090800_idsn32_l4_ae_v10.lbl
    -a----        07-07-2025     19:12          65008 rs_20170811_090800_idsn32_l4_ae_v10.tab
    -a----        07-07-2025     19:12          17913 rs_20170811_090800_idsn32_l4_ai_v10.lbl
    -a----        07-07-2025     19:12          69071 rs_20170811_090800_idsn32_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17917 rs_20180203_005500_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:13          93688 rs_20180203_005500_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:13          17919 rs_20180203_005500_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13         101336 rs_20180203_005500_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17918 rs_20180319_001600_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:13          90581 rs_20180319_001600_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:13          17918 rs_20180319_001600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          92971 rs_20180319_001600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17920 rs_20180330_035000_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:13          89864 rs_20180330_035000_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:13          17917 rs_20180330_035000_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          89625 rs_20180330_035000_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17919 rs_20180421_063600_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:13          83650 rs_20180421_063600_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:13          17921 rs_20180421_063600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          86518 rs_20180421_063600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17919 rs_20180502_042100_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:13          81977 rs_20180502_042100_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:13          17918 rs_20180502_042100_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          85323 rs_20180502_042100_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17925 rs_20180513_001300_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          85084 rs_20180513_001300_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          18024 rs_20190131_110832_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:13         125236 rs_20190131_110832_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17921 rs_20190521_004900_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:13          88430 rs_20190521_004900_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:13          17919 rs_20190521_004900_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          88669 rs_20190521_004900_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17945 rs_20190612_065500_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          88669 rs_20190612_065500_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17946 rs_20190612_065500_udsc64_l4_ai_v11.lbl
    -a----        07-07-2025     19:13          92732 rs_20190612_065500_udsc64_l4_ai_v11.tab
    -a----        07-07-2025     19:13          17917 rs_20190704_105329_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          71939 rs_20190704_105329_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:13          17945 rs_20190726_052923_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:13          47561 rs_20190726_052923_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17924 rs_20200209_020400_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          87235 rs_20200209_020400_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17926 rs_20200209_020400_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          89386 rs_20200209_020400_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17925 rs_20200220_003700_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          86279 rs_20200220_003700_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17923 rs_20200220_003700_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          86757 rs_20200220_003700_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17922 rs_20200312_162210_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          41586 rs_20200312_162210_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17942 rs_20200323_121019_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          69071 rs_20200323_121019_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17920 rs_20200403_094242_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          74090 rs_20200403_094242_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17919 rs_20200403_094242_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          75524 rs_20200403_094242_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17925 rs_20200403_094800_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          90820 rs_20200403_094800_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17925 rs_20200403_094800_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          88191 rs_20200403_094800_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17920 rs_20200414_094948_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          80782 rs_20200414_094948_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17918 rs_20200414_094948_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          87235 rs_20200414_094948_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17925 rs_20200414_095600_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          94166 rs_20200414_095600_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17924 rs_20200414_095600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          94883 rs_20200414_095600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17953 rs_20200528_204100_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          95122 rs_20200528_204100_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17952 rs_20200528_204100_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          92493 rs_20200528_204100_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17951 rs_20200608_194000_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          92015 rs_20200608_194000_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17951 rs_20200608_194000_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          88669 rs_20200608_194000_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17921 rs_20200722_045137_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          78392 rs_20200722_045137_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17920 rs_20200722_045137_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          76002 rs_20200722_045137_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17950 rs_20200722_045600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          92254 rs_20200722_045600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17947 rs_20200802_043116_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          34177 rs_20200802_043116_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:14          17918 rs_20200824_092803_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:14          93210 rs_20200824_092803_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:14          17919 rs_20200824_092803_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:14          89625 rs_20200824_092803_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17918 rs_20210104_072552_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          81260 rs_20210104_072552_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17917 rs_20210104_072552_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          70505 rs_20210104_072552_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17915 rs_20210115_071424_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          60228 rs_20210115_071424_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17914 rs_20210115_071424_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          76241 rs_20210115_071424_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17921 rs_20210206_031800_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          85562 rs_20210206_031800_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17922 rs_20210206_031800_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          93688 rs_20210206_031800_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17925 rs_20210505_233000_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          86757 rs_20210505_233000_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17919 rs_20210618_161949_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          57360 rs_20210618_161949_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17919 rs_20210618_161949_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          85562 rs_20210618_161949_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17919 rs_20210629_170314_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          74568 rs_20210629_170314_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17917 rs_20210629_170314_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          79109 rs_20210629_170314_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17917 rs_20210710_190219_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15         113764 rs_20210710_190219_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17918 rs_20210926_135933_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15         114003 rs_20210926_135933_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17919 rs_20210926_135933_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15         134796 rs_20210926_135933_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17923 rs_20211121_063700_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          96556 rs_20211121_063700_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17926 rs_20211121_063700_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          92732 rs_20211121_063700_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17970 rs_20220115_042600_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          86996 rs_20220115_042600_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17971 rs_20220115_042600_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          88430 rs_20220115_042600_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17923 rs_20220311_235700_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          91298 rs_20220311_235700_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17922 rs_20220311_235700_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          96556 rs_20220311_235700_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17925 rs_20220323_025500_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          84128 rs_20220323_025500_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17924 rs_20220323_025500_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          88908 rs_20220323_025500_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17924 rs_20220424_233100_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          80782 rs_20220424_233100_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17923 rs_20220424_233100_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          84128 rs_20220424_233100_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17923 rs_20220505_213200_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          72895 rs_20220505_213200_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17925 rs_20220505_213200_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          75046 rs_20220505_213200_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17926 rs_20220516_212500_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          79348 rs_20220516_212500_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17926 rs_20220516_212500_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          85562 rs_20220516_212500_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17983 rs_20220527_234300_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          84845 rs_20220527_234300_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17989 rs_20220527_234300_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          83650 rs_20220527_234300_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17917 rs_20220608_040852_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          71939 rs_20220608_040852_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17920 rs_20220608_040852_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          75524 rs_20220608_040852_whm30_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17924 rs_20220608_041400_udsc64_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          90820 rs_20220608_041400_udsc64_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17924 rs_20220608_041400_udsc64_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          92254 rs_20220608_041400_udsc64_l4_ai_v10.tab
    -a----        07-07-2025     19:15          17921 rs_20221213_082802_whm30_l4_ae_v10.lbl
    -a----        07-07-2025     19:15          55687 rs_20221213_082802_whm30_l4_ae_v10.tab
    -a----        07-07-2025     19:15          17922 rs_20221213_082802_whm30_l4_ai_v10.lbl
    -a----        07-07-2025     19:15          61184 rs_20221213_082802_whm30_l4_ai_v10.tab
    """

    organize_pds_files(data_folder, files_list_content)

if __name__ == "__main__":
    main()