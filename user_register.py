import bcrypt
import csv
import os
from user_verification import check_password

file_path = 'data/users.csv'

file_exists = os.path.isfile(file_path)

def is_empty_csv(file_path):
    # Check if the file exists
    if os.path.isfile(file_path):
        # Open the file in read mode
        with open(file_path, mode='r') as file:
            # Create a CSV reader object
            csv_reader = csv.reader(file)
            
            # Check if there are any rows in the CSV file
            if len(list(csv_reader)) < 1:
                return True  # File is empty except for headers
            else:
                return False  # File has data
    else:
        return True  # File does not exist

def binary_search(data, target_id):
    low, high = 0, len(data) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_id = int(data[mid][0])  # Convert to integer
        
        # Convert target_id to integer for comparison
        if mid_id == int(target_id):
            return True  # ID found
        elif mid_id < int(target_id):
            low = mid + 1
        else:
            high = mid - 1
    return False  # ID not found

def hash_password(password):
    # Generate a salt and hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed

def user_exists(id):
    data = []
    
    with open(file_path, mode='r') as file:
        data_reader = csv.reader(file)
        try:
            headers = next(data_reader)
        except StopIteration:
            # Handle empty file (no headers)
            return False
        
        for row in data_reader:
            data.append(row)
            
    if data and id:
        data.sort(key=lambda x: int(x[0]))
        return binary_search(data, id)
    else:
        return False  # No data in the file

def register_user(id, password):
    
    user_data = [f'{id}', f'{hash_password(password).decode("latin1")}']

    with open(file_path, mode='a', newline='') as file:
        data_writer = csv.writer(file)

        if not file_exists or is_empty_csv(file_path):
            data_writer.writerow(['id','password'])
        
        search_id_in_database = user_exists(user_data[0])
        
        if search_id_in_database:
            return False
        else:
            data_writer.writerow(user_data)
            return True

def load_users(file_path=file_path):
    users = {}
    
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        
        for row in data_reader:
            users[row['id']] = row['password']
            
    return users

def save_users(users, file_path=file_path):
    with open(file_path, mode='w', newline='') as file:
        fieldnames = ['id', 'password']
        data_writer = csv.DictWriter(file, fieldnames)
        data_writer.writeheader()
        
        for id, encrypted_password in users.items():
            data_writer.writerow({'id': id, 'password': encrypted_password})
       
def change_user_password(id, password, new_password):
    users = load_users()

    if str(id) in users:
        if check_password(password, users[str(id)]):
            users[str(id)] = hash_password(new_password).decode("latin1")
            save_users(users)
            return True
    return False
