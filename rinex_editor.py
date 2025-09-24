# imports
import tkinter as tk
from tkinter import filedialog
import os
import trim_decimate_compress_rinex

def select_file():
    """ Opens File Explorer and allows the user to select a RINEX file

    This function will open the File Explorer applicatin and allow the user to 
    select a RINEX file for trimming, decimating, and compressing. Only RINEX files
    with the format .2?o, where ? can be any character, can be selected.
    """
    file_path = filedialog.askopenfilename(title='Select a RINEX File', filetypes=[('RINEX File', '.2?o')])
    selected_file_var.set(file_path)
    if file_path: 
        selected_file_label.config(text=os.path.basename(file_path))

def run_program():
    """ Checks for errors in the user's input and calls trim_decimate_compress_rinex.py

    This function checks each parameter in the GUI for errors and, depending on if there
    is an error, will run trim_decimate_compress_rinex.py or throw an error at the
    appropriate location. The function checks whether a RINEX file has been selected,
    and if the formats of the start and stop times, as well as the decimating rate, are correct.
    """
    # variable that will determine if an error is thrown
    run = True
    # checks that a RINEX file has been selected
    selected_file = selected_file_var.get()
    if not selected_file:
        selected_file_status.config(text='Error')
        run = False
    else:
        selected_file_status.config(text='')
    # checks that the start time format is correct
    start_time = start_time_var.get()
    if start_time and (len(start_time) != 10 or not start_time.isdigit()):
        start_time_status.config(text='Error')
        run = False
    else:
        start_time_status.config(text='')
    # checks that the stop time format is correct
    stop_time = stop_time_var.get()
    if stop_time and (len(stop_time) != 10 or not stop_time.isdigit()):
        stop_time_status.config(text='Error')
        run = False
    else:
        stop_time_status.config(text='')
    # checks that the decimating rate format is correct
    decimate_rate = decimate_rate_var.get()
    if decimate_rate and not decimate_rate.isdigit():
        decimate_rate_status.config(text='Error')
        run = False
    else:
        decimate_rate_status.config(text='')
    # gets whether the gz compression option is selected
    compress_gz = compress_gz_var.get()
    # runs trim_decimate_compress_rinex.py if there are no errors 
    if run and (start_time or stop_time or decimate_rate or compress_gz):
        trim_decimate_compress_rinex.main(selected_file, start_time, stop_time, decimate_rate, compress_gz)

# creates the GUI
root = tk.Tk()
root.title('RINEX Editor')

# adds the button and accompanying text for file selection to the GUI
selected_file_var = tk.StringVar()
select_file_button = tk.Button(root, text='Select a RINEX File', command=select_file)
select_file_button.grid(row=0, column=0)
selected_file_label = tk.Label(root, text='No File Selected')
selected_file_label.grid(row=0, column=1)
selected_file_status = tk.Label(root, text='', fg='red')
selected_file_status.grid(row=0, column=2)

# adds the label and entry box for the start time to the GUI
start_time_var = tk.StringVar()
start_time_label = tk.Label(root, text='Start Time (yymmddhhmm, 24hr format)')
start_time_label.grid(row=1, column=0)
start_time_entry = tk.Entry(root, textvariable=start_time_var)
start_time_entry.grid(row=1, column=1)
start_time_status = tk.Label(root, text='', fg='red')
start_time_status.grid(row=1, column=2)

# adds the label and entry box for the stop time to the GUI
stop_time_var = tk.StringVar()
stop_time_label = tk.Label(root, text='Stop Time (yymmddhhmm, 24hr format)')
stop_time_label.grid(row=2, column=0)
stop_time_entry = tk.Entry(root, textvariable=stop_time_var)
stop_time_entry.grid(row=2, column=1)
stop_time_status = tk.Label(root, text='', fg='red')
stop_time_status.grid(row=2, column=2)

# adds the label and entry box for the decimating rate to the GUI
decimate_rate_var = tk.StringVar()
decimate_rate_label = tk.Label(root, text='Decimate Rate (seconds, integer >= 1)')
decimate_rate_label.grid(row=3, column=0)
decimate_rate_entry = tk.Entry(root, textvariable=decimate_rate_var)
decimate_rate_entry.grid(row=3, column=1)
decimate_rate_status = tk.Label(root, text='', fg='red')
decimate_rate_status.grid(row=3, column=2)

# adds the check box for file compression to the GUI
compress_gz_var = tk.BooleanVar()
compress_gz_button = tk.Checkbutton(root, text='Compress to .gz?', variable=compress_gz_var)
compress_gz_button.grid(row=4, column=0)

# adds the button for running trim_decimate_compress_rinex.py to the GUI
edit_button = tk.Button(root, text='Edit RINEX FIle', command=run_program)
edit_button.grid(row=4, column=1)

root.mainloop()