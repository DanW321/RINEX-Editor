# imports
from datetime import datetime
from datetime import timedelta
import os
import gzip

def trim_rinex(file: list, start_time: str | None, stop_time: str | None) -> list:
    """ Trims the RINEX data to be within the start and stop times

    This function trims the body of the RINEX file using the start
    and stop times provided by the user. The RINEX header is saved
    and passed to another function that will update it based on the
    new first and last observation times.

    :param file list: Array containing the RINEX file lines
    :param start_time str or None: The start time to which to trim the RINEX file
    :param stop_time str or None: The stop time to which to trim the RINEX file
    :return: An array containing the trimmed RINEX file lines
    :rtype: list
    """
    # creates flags and arrays to store and track data
    first_obs = None
    last_obs = None
    prev_obs = None
    write_flag = False
    header_flag = True
    header_array = []
    trimmed_data = []
    # loops through each line in the RINEX file
    for line in file:
        # stores the header in an array to be updated later
        if header_flag:
            header_array.append(line)
            if 'END OF HEADER' in line:
                header_flag = False
        # trims the body of the RINEX file using the user-provided start and stop times
        else:
            line_split = line.split()
            if observation_line_test(line_split):
                gnss_time = get_datetime(line_split)
                if start_time:
                    if gnss_time >= datetime.strptime(start_time, '%y%m%d%H%M') and not first_obs:
                        first_obs = line_split
                        write_flag = True
                else:
                    write_flag = True
                if stop_time:
                    if gnss_time > datetime.strptime(stop_time, '%y%m%d%H%M'):
                        last_obs = prev_obs
                        break
                prev_obs = line_split
            if write_flag:
                trimmed_data.append(line)
    # calls another function to update the header to reflect the data changes
    updated_header = update_header_trim(first_obs, last_obs, header_array)
    return updated_header + trimmed_data

def update_header_trim(first_obs: list, last_obs: list, header_array: list) -> list:
    """ Changes the header of the RINEX file to reflect the trimmed data

    This function removes certain lines from the RINEX header because their values
    are not known after trimming the data, and also calls another function that
    updates the first and last observation time entries in the header.

    :param first_obs list: List containing the time of the first GNSS track point
    :param last_obs list: List containing the time of the last GNSS track point
    :param header_array list: List containing the header of the original RINEX file
    :return: An array containing the updated header
    :rtype: list
    """
    updated_header = []
    text_to_flag = ['# OF OBS', '# OF SATELLITES']
    # loops through each line in the header
    for line in header_array:
        add_line = True
        # flags lines that are no longer accurate
        for entry in text_to_flag:
            if entry in line:
                add_line = False
        # updates the observation time lines
        if add_line:
            if 'TIME OF FIRST OBS' in line and first_obs:
                line = update_time_obs(line, first_obs)
            elif 'TIME OF LAST OBS' in line and last_obs:
                line = update_time_obs(line, last_obs)
            updated_header.append(line)
    return updated_header

def decimate_rinex(file: list, decimate_rate: int) -> list:
    """ Decimates the RINEX file to the user-provided rate

    This function takes the first GNSS observation in the file and then looks
    for observations at the time of that observation plus some multiple of the
    user-provided rate. All other observations are discarded.

    :param file list: Array containing the RINEX file lines
    :param decimate_rate int: The rate at which to decimate the RINEX file observations
    :return: An array containing the decimated RINEX file lines
    :rtype: list
    """
    # creates flags and arrays to store and track data
    first_obs = None
    last_obs = None
    prev_time = None
    write_flag = False
    header_flag = True
    header_array = []
    decimated_data = []
    # loops through each line in the RINEX file
    for line in file:
        # stores the header in an array to be updated later
        if header_flag:
            header_array.append(line)
            if 'END OF HEADER' in line:
                header_flag = False
        # decimates the observations in the RINEX file to the user-provided rate
        else:
            line_split = line.split()
            if observation_line_test(line_split):
                gnss_time = get_datetime(line_split)
                if not first_obs and gnss_time.second == decimate_rate:
                    first_obs = line_split
                    prev_time = gnss_time
                    write_flag = True
                elif first_obs:
                    if prev_time + timedelta(seconds = decimate_rate) != gnss_time:
                        write_flag = False
                    elif prev_time + timedelta(seconds = decimate_rate) == gnss_time:
                        write_flag = True
                        prev_time = gnss_time
                        last_obs = line_split
            if write_flag:
                decimated_data.append(line)
    # calls another function to update the header to reflect the data changes
    updated_header = update_header_decimate(first_obs, last_obs, header_array, decimate_rate)
    return updated_header + decimated_data

def update_header_decimate(first_obs: list, last_obs: list, header_array: list, decimate_rate: int) -> list:
    """ Changes the header of the RINEX file to reflect the decimated data

    This function removes certain lines from the RINEX header because their values
    are not known after decimating the data, and also calls another function that
    updates the last observation time entry in the header.

    :param first_obs list: List containing the time of the first GNSS track point
    :param last_obs list: List containing the time of the last GNSS track point
    :param header_array list: List containing the header of the original RINEX file
    :param decimate_rate int: The rate at which to decimate the RINEX file observations
    :return: An array containing the updated header
    :rtype: list
    """
    updated_header = []
    text_to_flag = ['# OF OBS', '# OF SATELLITES']
    # loops through each line in the header
    for line in header_array:
        add_line = True
        # flags lines that are no longer accurate
        for entry in text_to_flag:
            if entry in line:
                add_line = False
        if add_line:
            # updates the INTERVAL line with the new decimated rate
            if 'INTERVAL' in line:
                new_line = ''
                space_tracker = get_line_spaces(list(line))
                line_split = line.split()
                rate_str = str(decimate_rate) + '.000'
                new_line += ' ' * (space_tracker[0] + len(line_split[0]) - len(rate_str)) + rate_str
                new_line += line[len(new_line):]
                line = new_line
            # updates the TIME OF FIRST OBS line with the new first observation time
            elif 'TIME OF FIRST OBS' in line:
                line = update_time_obs(line, first_obs)
            # updates the TIME OF LAST OBS line with the new last observation time
            elif 'TIME OF LAST OBS' in line:
                line = update_time_obs(line, last_obs)
            updated_header.append(line)
    return updated_header

def get_line_spaces(line: list) -> list:
    """ Gets the number of spaces between each text entry in a line

    :param line list: Line in the RINEX header
    :return: An array containing the number of spaces between each text entry
    :rtype: list
    """
    space_tracker = []
    spaces = 0
    for char in line:
        if char == ' ':
            spaces += 1
        else:
            if spaces > 0:
                space_tracker.append(spaces)
            spaces = 0
    return space_tracker

def update_time_obs(curr_line: str, new_time: list) -> str:
    """ Updates the observation time header entries

    This function updates the 'TIME OF FIRST OBS' or 'TIME OF LAST OBS' entry
    in the header to reflect the new start and stop times.

    :param curr_line str: Line of the header containing the old start or stop time
    :param new_time list: List containing the new start or stop time
    :return: a string with the new start or stop time to insert in the RINEX header
    :rtype: str
    """
    space_tracker = get_line_spaces(list(curr_line))
    new_line = ""
    curr_line_split = curr_line.split()
    # loops through each time entry in the header line
    for i in range(6):
        new_time_entry = new_time[i]
        old_time_entry = curr_line_split[i]
        # adds the year with correct formatting to the updated line
        if i == 0:
            new_line += " " * space_tracker[i]
            new_line += "20" + new_time_entry
        # adds the month, day, hour, minute, or second to the updated line
        else:
            if len(new_time_entry) < len(old_time_entry):
                new_line += " " * (space_tracker[i] + 1)
            elif len(new_time_entry) == len(old_time_entry):
                new_line += " " * space_tracker[i]
            elif len(new_time_entry) > len(old_time_entry):
                new_line += " " * (space_tracker[i] - 1)
            new_line += new_time_entry
    # adds the remainder of the old line to the new line
    new_line += curr_line[len(new_line):]
    return new_line

def get_datetime(line: list) -> datetime.date:
    """ Converts a list containing a date to a datetime object

    :param line list: List containing date information
    :return: A datetime object
    :rtype: datetime.date
    """
    yy = line[0].zfill(2)
    mo = line[1].zfill(2)
    dd = line[2].zfill(2)
    hh = line[3].zfill(2)
    mi = line[4].zfill(2)
    seconds_milliseconds = line[5].split('.')
    ss = seconds_milliseconds[0].zfill(2)
    ms = seconds_milliseconds[1][:4]
    time = yy + mo + dd + hh + mi + ss + ms
    return datetime.strptime(time, '%y%m%d%H%M%S%f')

def observation_line_test(line: list) -> bool:
    """ Checks if a line in a RINEX file is the start of a GNSS observation

    :param line list: The line of the file
    :return: True or False depending on whether the line is a GNSS observation header
    :rtype: bool
    """
    if not line:
        return False
    else:
        GNSS_codes = ['G', 'R', 'E', 'C', 'S']
        flag = True
        if len(line) < 8 or 'EVENT' in line:
            flag = False
        if not any(code in line[-1] for code in GNSS_codes):
            flag = False
        return flag

def main(rinex_file: str, start_time: str | None, stop_time: str | None, decimate_rate: str | None, compress_gz: bool):
    """ Calls the trim and decimate functions, and compresses the file

    Depending on if the user wants to trim or decimate their RINEX file, or both, this 
    function will call those functions defined above and write the outputs to a new file.
    The name of the new file is also determined by this function. If the user has chosen
    to compress the RINEX file, compressed file will be saved. If a file is trimmed/decimated 
    AND compressed, two files will be saved. The first will be the trimmed/decimated file,
    and the second will be the zipped version of this trimmed/decimated file.

    :param rinex_file str: The path to the RINEX file
    :param start_time str or None: The start time to which to trim the RINEX file
    :param stop_time str or None: The stop time to which to trim the RINEX file
    :param decimate_rate str or None: The rate at which to decimate the RINEX file observations
    :param compress_gz bool: Whether or not to compress the RINEX file
    """
    path, file_name = os.path.split(rinex_file)
    base_name, ext = os.path.splitext(file_name)
    text_to_add = ''
    file = []
    with open(rinex_file, 'r') as input_f:
        file = input_f.readlines()
    if start_time or stop_time:
        file = trim_rinex(file, start_time, stop_time)
        text_to_add += '_trimmed'
    if decimate_rate:
        file = decimate_rinex(file, int(decimate_rate))
        text_to_add += '_decimated_' + decimate_rate + 's'
    rinex_output = path + '/' + base_name + text_to_add + ext
    with open(rinex_output, 'w') as output_f:
        output_f.writelines(file)
    if compress_gz:
        with open(rinex_output, 'rb') as input_f:
            with gzip.open(rinex_output + '.gz', 'wb') as f_out:
                f_out.writelines(input_f)