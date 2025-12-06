import bcrypt
import csv
import os

file_path = 'data/users.csv'

file_exists = os.path.isfile(file_path)

def convert_to_byte_string(s):
    return s.encode('latin1')  # Directly convert to byte string

def check_password(password, hashed):
    hashed = convert_to_byte_string(hashed)
    return bcrypt.checkpw(password.encode(), hashed)

def binary_search(data, target_id):
    low, high = 0, len(data) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_id = int(data[mid][0])
        
        if mid_id == int(target_id):
            return data[mid]  # ID found, retrieves the list or row with the data
        elif mid_id < int(target_id):
            low = mid + 1
        else:
            high = mid - 1
    return None  # ID not found

def user_exists(id):
    data = []
    
    with open(file_path, mode='r') as file:
        data_reader = csv.reader(file)
        try:
            headers = next(data_reader)
        except StopIteration:
            # Handle empty file (no headers)
            return None
        
        for row in data_reader:
            data.append(row)
            
    if data and id:
        data.sort(key=lambda x: int(x[0]))
        return binary_search(data, id)
    else:
        return None  # No data in the file

def user_verificate(id, password):
    user = user_exists(id)
    
    if user:
        if check_password(password, user[1]):
            return 'logged'
        else:
            return 'incorrectpassword'
    else:
        return 'usernotfound'