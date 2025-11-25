-- WhatsApp Customer Service Bot Database Schema
-- MySQL Database Initialization Script

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS whatsapp_bot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE whatsapp_bot;

-- Table: conversations
-- Stores all WhatsApp messages and bot responses
CREATE TABLE IF NOT EXISTS conversations (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_phone VARCHAR(20) NOT NULL,
    user_message TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    confidence_score FLOAT DEFAULT NULL,
    retrieved_context TEXT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_phone (user_phone),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: sessions
-- Tracks active chat sessions with conversation context
CREATE TABLE IF NOT EXISTS sessions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_phone VARCHAR(20) NOT NULL UNIQUE,
    session_id VARCHAR(100) NOT NULL UNIQUE,
    conversation_history JSON DEFAULT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    ended_at TIMESTAMP NULL DEFAULT NULL,
    INDEX idx_user_phone (user_phone),
    INDEX idx_session_id (session_id),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: escalations
-- Logs when bot hands off to live agent
CREATE TABLE IF NOT EXISTS escalations (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_phone VARCHAR(20) NOT NULL,
    session_id VARCHAR(100) NOT NULL,
    reason VARCHAR(255) DEFAULT NULL,
    last_user_message TEXT DEFAULT NULL,
    escalated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL DEFAULT NULL,
    resolved_by VARCHAR(100) DEFAULT NULL,
    status ENUM('pending', 'in_progress', 'resolved') DEFAULT 'pending',
    INDEX idx_user_phone (user_phone),
    INDEX idx_status (status),
    INDEX idx_escalated_at (escalated_at),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: knowledge_updates
-- Tracks when knowledge base data is updated
CREATE TABLE IF NOT EXISTS knowledge_updates (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    update_type ENUM('document', 'structured', 'url') NOT NULL,
    source_path VARCHAR(500) NOT NULL,
    file_hash VARCHAR(64) DEFAULT NULL,
    num_chunks INT DEFAULT NULL,
    status ENUM('processing', 'completed', 'failed') DEFAULT 'processing',
    error_message TEXT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL DEFAULT NULL,
    INDEX idx_update_type (update_type),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: analytics
-- Stores analytics and metrics for bot performance
CREATE TABLE IF NOT EXISTS analytics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL,
    total_messages INT DEFAULT 0,
    successful_responses INT DEFAULT 0,
    escalations INT DEFAULT 0,
    avg_confidence_score FLOAT DEFAULT NULL,
    unique_users INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_date (date),
    INDEX idx_date (date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Initial data
-- Insert default analytics record for today
INSERT INTO analytics (date, total_messages, successful_responses, escalations, unique_users)
VALUES (CURDATE(), 0, 0, 0, 0)
ON DUPLICATE KEY UPDATE date=date;

SELECT 'Database schema created successfully!' AS status;
