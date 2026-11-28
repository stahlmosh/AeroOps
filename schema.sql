CREATE DATABASE IF NOT EXISTS airport_ops CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE airport_ops;

CREATE TABLE airlines (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  code VARCHAR(3) NOT NULL UNIQUE,
  country VARCHAR(80) NOT NULL
);
CREATE TABLE aircraft (
  id INT AUTO_INCREMENT PRIMARY KEY,
  registration VARCHAR(12) NOT NULL UNIQUE,
  model VARCHAR(80) NOT NULL,
  capacity INT NOT NULL,
  airline_id INT NOT NULL,
  FOREIGN KEY (airline_id) REFERENCES airlines(id)
);
CREATE TABLE gates (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(8) NOT NULL UNIQUE,
  terminal VARCHAR(30) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'Available'
);
CREATE TABLE staff (
  id INT AUTO_INCREMENT PRIMARY KEY,
  employee_no VARCHAR(16) NOT NULL UNIQUE,
  name VARCHAR(100) NOT NULL,
  role VARCHAR(60) NOT NULL,
  shift VARCHAR(30) NOT NULL,
  terminal VARCHAR(30) NOT NULL
);
CREATE TABLE flights (
  id INT AUTO_INCREMENT PRIMARY KEY,
  flight_no VARCHAR(10) NOT NULL UNIQUE,
  origin VARCHAR(80) NOT NULL,
  destination VARCHAR(80) NOT NULL,
  scheduled_time DATETIME NOT NULL,
  direction ENUM('Arrival','Departure') NOT NULL,
  status ENUM('On time','Boarding','Delayed','Cancelled','Landed','Departed') NOT NULL DEFAULT 'On time',
  airline_id INT NOT NULL,
  aircraft_id INT NOT NULL,
  gate_id INT NULL,
  FOREIGN KEY (airline_id) REFERENCES airlines(id),
  FOREIGN KEY (aircraft_id) REFERENCES aircraft(id),
  FOREIGN KEY (gate_id) REFERENCES gates(id)
);

INSERT INTO airlines (name, code, country) VALUES
('IndiGo','6E','India'), ('Air India','AI','India'), ('Emirates','EK','UAE');
INSERT INTO aircraft (registration, model, capacity, airline_id) VALUES
('VT-IFX','Airbus A320neo',180,1), ('VT-ANB','Airbus A350-900',316,2), ('A6-EQK','Boeing 777-300ER',354,3);
INSERT INTO gates (code, terminal, status) VALUES
('A12','Terminal 1','Occupied'), ('A14','Terminal 1','Available'), ('B03','Terminal 2','Occupied'), ('B05','Terminal 2','Available');
INSERT INTO staff (employee_no,name,role,shift,terminal) VALUES
('EMP-1042','Aarav Mehta','Ground Operations','Morning','Terminal 1'),
('EMP-1088','Diya Nair','Gate Coordinator','Evening','Terminal 2'),
('EMP-1130','Kabir Shah','Airside Safety','Morning','Terminal 1');
INSERT INTO flights (flight_no,origin,destination,scheduled_time,direction,status,airline_id,aircraft_id,gate_id) VALUES
('6E 214','Mumbai (BOM)','Delhi (DEL)','2026-11-28 09:20:00','Departure','On time',1,1,1),
('AI 803','Delhi (DEL)','Bengaluru (BLR)','2026-11-28 10:05:00','Departure','Boarding',2,2,3),
('EK 501','Dubai (DXB)','Mumbai (BOM)','2026-11-28 10:40:00','Arrival','Delayed',3,3,NULL),
('6E 631','Chennai (MAA)','Mumbai (BOM)','2026-11-28 11:15:00','Arrival','On time',1,1,NULL);
