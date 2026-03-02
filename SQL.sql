CREATE DATABASE GestorContrasenas;
GO

USE GestorContrasenas;
GO

CREATE TABLE Usuarios (
    Id INT PRIMARY KEY IDENTITY,
    Username VARCHAR(50) UNIQUE NOT NULL,
    PasswordHash VARCHAR(255) NOT NULL,
    FechaCreacion DATETIME DEFAULT GETDATE()
);

ALTER TABLE Usuarios
ADD Email VARCHAR(150);

UPDATE Usuarios
SET Email = Username + '@correo.local';

ALTER TABLE Usuarios
ALTER COLUMN Email VARCHAR(150) NOT NULL;

CREATE UNIQUE INDEX IX_Usuarios_Email
ON Usuarios(Email);

ALTER TABLE Usuarios
ADD Rol VARCHAR(20) DEFAULT 'USER';

ALTER TABLE Usuarios
ADD Activo BIT DEFAULT 1;

UPDATE Usuarios
SET Rol = 'ADMIN'
WHERE Username = 'jose2291';

UPDATE Usuarios
SET Activo = 1
WHERE Activo IS NULL;

ALTER TABLE Usuarios
ALTER COLUMN Activo BIT NOT NULL;

ALTER TABLE Usuarios
ADD ResetToken VARCHAR(10) NULL,
    ResetExpira DATETIME NULL;

CREATE TABLE Passwords (
    Id INT PRIMARY KEY IDENTITY,
    UsuarioId INT,
    Sitio VARCHAR(100),
    Email VARCHAR(100),
    PasswordEncriptado VARCHAR(255),
    FechaCreacion DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (UsuarioId) REFERENCES Usuarios(Id)
);


CREATE TABLE Auditoria (
    Id INT PRIMARY KEY IDENTITY,
    TablaAfectada VARCHAR(50) NOT NULL,
    RegistroId INT NOT NULL,
    Accion VARCHAR(20) NOT NULL, -- INSERT, UPDATE, DELETE
    UsuarioId INT NOT NULL,
    Fecha DATETIME DEFAULT GETDATE(),
    ValoresAnteriores NVARCHAR(MAX) NULL,
    ValoresNuevos NVARCHAR(MAX) NULL,
    FOREIGN KEY (UsuarioId) REFERENCES Usuarios(Id)
);

CREATE TABLE PasswordHistorial (
    Id INT PRIMARY KEY IDENTITY(1,1),
    PasswordId INT NOT NULL,
    Sitio NVARCHAR(200),
    Email NVARCHAR(200),
    PasswordEncriptado NVARCHAR(MAX),
    ModificadoPor INT NOT NULL,
    FechaModificacion DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (PasswordId) REFERENCES Passwords(Id),
    FOREIGN KEY (ModificadoPor) REFERENCES Usuarios(Id)
);

INSERT INTO Usuarios (Username, PasswordHash, Rol)
VALUES (
    'admin',
    '$2b$12$gLvRPZkVDpc.5cYyYwZ/zuaDAf8YpFnYa/v0o5LdH8DvlvplfI2Wi',
    'ADMIN'
);

SELECT COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Usuarios';

ALTER TABLE Usuarios
ADD Rol NVARCHAR(20) DEFAULT 'USER';

UPDATE Usuarios
SET Rol = 'ADMIN'
WHERE Username = 'admin';

SELECT Id, Username, Rol FROM Usuarios;

INSERT INTO Usuarios (Username, PasswordHash, Rol)
VALUES (
    'admin',
    '$2b$12$wQJgTMZAPpbjrhrpXNC0Mu7n8QrgxDjrPVZPHD6qSpzjlnJJZnnZC',
    'ADMIN'
);

SELECT * FROM Usuarios;

ALTER TABLE Passwords
ADD Eliminado BIT NOT NULL DEFAULT 0;

select * from Usuarios

SELECT Id, Username, Email, Rol FROM Usuarios;

SELECT COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Usuarios';