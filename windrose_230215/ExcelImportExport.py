from datetime import datetime
import os
import subprocess
import tkinter as tk
from tkinter import messagebox

import matplotlib.pyplot as plt
import openpyxl
from openpyxl.drawing.image import Image as XLImage
import pandas as pd
from PIL import Image

from WindRose import WindRose

# Check that excel.exe is not running (Windows)
if os.name == "nt":
    PosibAnswers = [
        "I have saved my work and manually closed excel",
        "I cannot close excel, kill the process",
    ]
    result = subprocess.run(
        ["tasklist", "/FI", "imagename eq excel.exe", "/fo", "table", "/nh"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    root = tk.Tk()
    root.withdraw()
    while "EXCEL.EXE" in result.upper():
        kill_excel = messagebox.askyesno(
            "EXCEL IS RUNNING!",
            "Excel is running.\nSave your work and close excel (No), or force-kill EXCEL.EXE (Yes).",
        )
        if kill_excel:
            subprocess.run(["taskkill", "/IM", "Excel.exe", "/F", "/T"], check=False)
        result = subprocess.run(
            ["tasklist", "/FI", "imagename eq excel.exe", "/fo", "table", "/nh"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
    root.destroy()

# Reading data, creating windrose, writing output table and saving image into file
ExcelName = os.path.join(os.getcwd(), "wind data.xlsx")
OutputExcel = os.path.join(os.getcwd(), "wind data outputs.xlsx")
if os.path.exists(OutputExcel):
    os.remove(OutputExcel)

data = pd.read_excel(ExcelName, sheet_name="Data").to_numpy()
direction = data[:, 0]
speed = data[:, 1]

Options = [
    "anglenorth", 0,
    "angleeast", 90,
    "labels", ["N (0°)", "S (180°)", "E (90°)", "W (270°)"],
    "freqlabelangle", 45,
]

figure_handle, count, speeds, directions, Table, *_ = WindRose(direction, speed, Options)

ImageName = f"WindRose_{datetime.now().strftime('%y%m%d_%H%M%S')}.png"
figure_handle.savefig(ImageName, dpi=150)
plt.close(figure_handle)

# Write output table to Sheet 1 starting at A1 and embed scaled image
wb = openpyxl.Workbook()
ws = wb.active
for row in Table:
    ws.append(list(row))

with Image.open(ImageName) as img:
    width, height = img.size

# Match MATLAB's pixels -> points * 0.75 scaling
xl_img = XLImage(ImageName)
xl_img.width = width * 0.75 * 0.75
xl_img.height = height * 0.75 * 0.75
ws.add_image(xl_img, f"B{len(Table) + 2}")

wb.save(OutputExcel)