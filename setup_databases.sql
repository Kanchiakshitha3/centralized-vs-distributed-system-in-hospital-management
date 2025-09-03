CREATE DATABASE HospitalDB1;
CREATE DATABASE HospitalDB2;
CREATE DATABASE HospitalDB3;
USE HospitalDB1;

CREATE TABLE PatientRecords (
    PatientID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100),
    Age INT,
    MedicalHistory TEXT
);
USE HospitalDB2;

CREATE TABLE Bills (
    BillID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT,
    Amount DECIMAL(10,2),
    Date DATE
);
USE HospitalDB3;

CREATE TABLE Xrays (
    XrayID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT,
    FilePath VARCHAR(255)
);
CREATE DATABASE HospitalDB;
USE HospitalDB;

CREATE TABLE PatientRecords (
    PatientID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100),
    Age INT,
    MedicalHistory TEXT
);

CREATE TABLE Bills (
    BillID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT,
    Amount DECIMAL(10,2),
    Date DATE
);

CREATE TABLE Xrays (
    XrayID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT,
    FilePath VARCHAR(255)
);
USE HospitalDB1;
SHOW TABLES;
USE HospitalDB2;
SHOW TABLES;
