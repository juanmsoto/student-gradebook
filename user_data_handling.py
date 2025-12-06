import csv
import os

file_path = 'data/users_data.csv'
file_exists = os.path.isfile(file_path)

def is_empty_csv(file_path):
    if file_exists:
        with open(file_path, mode='r') as file:
            csv_reader = csv.reader(file)
            
            if len(list(csv_reader)) < 1:
                return True
            else:
                return False
    else:
        return True

def get_user_data(student_id):
    user_data = []
    
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        
        for row in data_reader:
            if row['id'] == str(student_id):
                return {
                    'id': row['id'],
                    'name': row['name'],
                    'lastname': row['lastname'],
                    'major': row['major'],
                    'email': row['email']
                }
        return None

def store_user_data(id,name,lastname,major,email):
    user_data = [f'{id}', f'{name}', f'{lastname}', f'{major}', f'{email}']
    
    with open(file_path, mode='a', newline='') as file:
        data_writer = csv.writer(file)
        
        if not file_exists or is_empty_csv(file_path):
            data_writer.writerow(['id','name','lastname','major','email'])
        
        data_writer.writerow(user_data)
        
def load_users_data(file_path=file_path):
    users_data = {}
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        
        for row in data_reader:
            users_data[row['id']] = {
                'name': row['name'],
                'lastname': row['lastname'],
                'major': row['major'],
                'email': row['email']
            }
        return users_data

def save_users_data(users_data, file_path=file_path):
    with open(file_path, mode='w', newline='') as file:
        fieldnames = ['id', 'name', 'lastname', 'major', 'email']
        data_writer = csv.DictWriter(file, fieldnames)
        data_writer.writeheader()
        
        for id, data in users_data.items():
            data_writer.writerow({'id': id, 'name': data['name'], 'lastname': data['lastname'], 'major': data['major'], 'email': data['email']})

def change_user_data(id, new_name, new_lastname, new_major, new_email):
    users_data = load_users_data()
    
    if str(id) in users_data:
        users_data[str(id)]['major'] = new_major
        if new_name:
            users_data[str(id)]['name'] = new_name
        if new_lastname:
            users_data[str(id)]['lastname'] = new_lastname
        if new_email and new_email != users_data[str(id)]['email']:
            users_data[str(id)]['email'] = new_email
        save_users_data(users_data)
        return True
    return False