import csv
from user_register import load_users, save_users
from user_data_handling import load_users_data, save_users_data
from enrollments_data_handling import load_enrollments, save_enrollments

def delete_user(id):
    users = load_users()
    users_data = load_users_data()
    user_enrollments = load_enrollments()
    
    if str(id) in users:
        del users[str(id)]
        save_users(users)
    if str(id) in users_data:
        del users_data[str(id)]
        save_users_data(users_data)
    if str(id) in user_enrollments:
        del user_enrollments[str(id)]
        save_enrollments(user_enrollments)
    return True