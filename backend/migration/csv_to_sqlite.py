"""
Script de migración de CSV a SQLite
"""
import csv
import logging
from pathlib import Path
from backend.repositories.user_repository import UserRepository
from backend.repositories.user_data_repository import UserDataRepository
from backend.repositories.course_repository import CourseRepository
from backend.repositories.enrollment_repository import EnrollmentRepository
from config.settings import (
    CSV_USERS, CSV_USERS_DATA, CSV_COURSES, CSV_ENROLLMENTS, DB_PATH
)

logger = logging.getLogger(__name__)

def migrate_csv_to_sqlite():
    """Migra todos los datos de CSV a SQLite"""
    logger.info("Starting CSV to SQLite migration...")
    
    # Inicializar repositorios
    user_repo = UserRepository()
    user_data_repo = UserDataRepository()
    course_repo = CourseRepository()
    enrollment_repo = EnrollmentRepository()
    
    # Migrar usuarios
    if CSV_USERS.exists():
        logger.info("Migrating users...")
        migrated_users = 0
        with open(CSV_USERS, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if user_repo.create(row['id'], row['password']):
                    migrated_users += 1
        logger.info(f"Migrated {migrated_users} users")
    
    # Migrar datos de usuarios
    if CSV_USERS_DATA.exists():
        logger.info("Migrating user data...")
        migrated_data = 0
        with open(CSV_USERS_DATA, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if user_data_repo.create(
                    row['id'], row['name'], row['lastname'],
                    row['major'], row['email']
                ):
                    migrated_data += 1
        logger.info(f"Migrated {migrated_data} user data records")
    
    # Migrar cursos
    if CSV_COURSES.exists():
        logger.info("Migrating courses...")
        migrated_courses = 0
        with open(CSV_COURSES, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if course_repo.create(
                    row['course_id'], row['course_name'], row['instructor']
                ):
                    migrated_courses += 1
        logger.info(f"Migrated {migrated_courses} courses")
    
    # Migrar inscripciones
    if CSV_ENROLLMENTS.exists():
        logger.info("Migrating enrollments...")
        migrated_enrollments = 0
        with open(CSV_ENROLLMENTS, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if enrollment_repo.create(
                    row['id'], row['course_id'], row['grade']
                ):
                    migrated_enrollments += 1
        logger.info(f"Migrated {migrated_enrollments} enrollments")
    
    logger.info("Migration completed successfully!")

if __name__ == '__main__':
    from config.logging_config import setup_logging
    setup_logging()
    migrate_csv_to_sqlite()

