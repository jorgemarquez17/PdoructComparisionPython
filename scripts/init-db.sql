-- ============================================
-- Product Comparison API
-- Script de inicialización de base de datos
-- ============================================

CREATE DATABASE IF NOT EXISTS product_comparison_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE product_comparison_db;

-- Nota: Las tablas se crean automáticamente con SQLAlchemy
-- Este script es para configuración adicional

-- Crear usuario de aplicación (opcional, para producción)
-- CREATE USER IF NOT EXISTS 'app_user'@'%' IDENTIFIED BY 'app_password';
-- GRANT SELECT, INSERT, UPDATE, DELETE ON product_comparison_db.* TO 'app_user'@'%';
-- FLUSH PRIVILEGES;
