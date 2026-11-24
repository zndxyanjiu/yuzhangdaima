import os
import subprocess
from datetime import datetime
import tkinter as tk
from tkinter import messagebox

import matplotlib.pyplot as plt
import openpyxl
from openpyxl.drawing.image import Image as XLImage
import pandas as pd
from PIL import Image


def check_and_close_excel():
    """Check if EXCEL.EXE is running (Windows) and prompt to close or kill it."""
    if os.name != "nt":
        return

    def is_excel_running():
        res = subprocess.run(
            ["tasklist", "/FI", "imagename eq excel.exe", "/fo", "table", "/nh"],
            capture_output=True,
            text=True,
            check=False,
        )
        return "EXCEL.EXE" in res.stdout.upper()

    root = tk.Tk()
    root.withdraw()
    while is_excel_running():
        kill = messagebox.askyesno(
            "EXCEL IS RUNNING!",
            "Excel is running.\n"
            "Save your work and close Excel manually (No), "
            "or click Yes to force-kill EXCEL.EXE.",
        )
        if kill:
            subprocess.run(["taskkill", "/IM", "Excel.exe", "/F", "/T"], check=False)
    root.destroy()


def run_excel_import_export():
    """
    Read wind data, generate wind rose via external `wind_rose`,
    export table and embedded image into `wind data outputs.xlsx`.
    """
    check_and_close_excel()

    cwd = os.getcwd()
    excel_name = os.path.join(cwd, "wind data.xlsx")
    output_excel = os.path.join(cwd, "wind data outputs.xlsx")
    if os.path.exists(output_excel):
        os.remove(output_excel)

    data = pd.read_excel(excel_name, sheet_name="Data").to_numpy()
    direction = data[:, 0]
    speed = data[:, 1]

    options = {
        "anglenorth": 0,
        "angleeast": 90,
        "labels": ["N (0°)", "S (180°)", "E (90°)", "W (270°)"],
        "freqlabelangle": 45,
    }

    # Assumes `wind_rose` (Python port of MATLAB WindRose) is imported/defined
    fig, count, speeds, directions, table = wind_rose(direction, speed, options)

    # Save figure to timestamped PNG
    image_name = f"WindRose_{datetime.now().strftime('%y%m%d_%H%M%S')}.png"
    image_path = os.path.join(cwd, image_name)
    fig.savefig(image_path, dpi=150)
    plt.close(fig)

    # Write table to Sheet 1 starting at A1 and embed scaled image at B{nrows+2}
    wb = openpyxl.Workbook()
    ws = wb.active
    for row in table:
        ws.append(list(row))

    with Image.open(image_path) as im:
        width, height = im.size

    xl_img = XLImage(image_path)
    # Match MATLAB's 0.75 scale factor (pixels -> points * 0.75)
    xl_img.width = width * 0.75 * 0.75
    xl_img.height = height * 0.75 * 0.75
    anchor_cell = f"B{len(table) + 2}"
    ws.add_image(xl_img, anchor_cell)

    wb.save(output_excel)


if __name__ == "__main__":
    run_excel_import_export()