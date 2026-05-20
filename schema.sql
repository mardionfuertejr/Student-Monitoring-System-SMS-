-- =======================================================
-- Database Schema for Student Monitoring System (SMS)
-- =======================================================

CREATE DATABASE IF NOT EXISTS `teacher_sms`;
USE `teacher_sms`;

-- 1. Table structure for `user_accounts`
CREATE TABLE IF NOT EXISTS `user_accounts` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) UNIQUE NOT NULL,
    `password` VARCHAR(255) NOT NULL,
    `recovery_pin` VARCHAR(255) NOT NULL,
    `role` VARCHAR(20) DEFAULT 'Teacher'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Table structure for `student_records`
CREATE TABLE IF NOT EXISTS `student_records` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `student_id` VARCHAR(50) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `address` TEXT,
    `contact` VARCHAR(255),
    `guardian_name` VARCHAR(100),
    `teacher_id` INT,
    UNIQUE KEY `unique_student_teacher` (`student_id`, `teacher_id`),
    CONSTRAINT `fk_students_teacher` FOREIGN KEY (`teacher_id`) 
        REFERENCES `user_accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Table structure for `attendance_logs`
CREATE TABLE IF NOT EXISTS `attendance_logs` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `student_id` VARCHAR(50) NOT NULL,
    `date` DATE NOT NULL,
    `subject` VARCHAR(50) NOT NULL,
    `status` VARCHAR(20) NOT NULL,
    `teacher_id` INT,
    UNIQUE KEY `unique_attendance` (`student_id`, `date`, `subject`, `teacher_id`),
    CONSTRAINT `fk_attendance_teacher` FOREIGN KEY (`teacher_id`) 
        REFERENCES `user_accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Table structure for `course_subjects`
CREATE TABLE IF NOT EXISTS `course_subjects` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `subject_name` VARCHAR(100) NOT NULL,
    `teacher_id` INT,
    UNIQUE KEY `unique_subject_teacher` (`subject_name`, `teacher_id`),
    CONSTRAINT `fk_subjects_teacher` FOREIGN KEY (`teacher_id`) 
        REFERENCES `user_accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Table structure for `activity_history`
CREATE TABLE IF NOT EXISTS `activity_history` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL,
    `action` TEXT NOT NULL,
    `timestamp` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    KEY `idx_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =======================================================
-- Seeding Initial Accounts (SHA-256 Encrypted Passwords)
-- =======================================================

-- Default System Administrator Account
-- Username: admin | Password: admin | Recovery PIN: ADMIN-PIN
INSERT INTO `user_accounts` (`username`, `password`, `recovery_pin`, `role`) 
VALUES ('admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', '279930f3f31cf38d4f40f09a565bf75e648c66c3c5443fa4de2f0367f08d4b3c', 'System Admin')
ON DUPLICATE KEY UPDATE `username`=`username`;

-- Default Teacher Account
-- Username: teacher | Password: admin123 | Recovery PIN: SMS-2026
INSERT INTO `user_accounts` (`username`, `password`, `recovery_pin`, `role`) 
VALUES ('teacher', '24078894b8496bf287b7de3d7f9556a337583f6f9661cb5e38148b1d6abf9850', '2885973efbe63a436cc546059d09cb8d95155799c9225f190e3f0190875e5330', 'Teacher')
ON DUPLICATE KEY UPDATE `username`=`username`;
