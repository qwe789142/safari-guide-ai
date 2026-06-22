CREATE TABLE IF NOT EXISTS animal_main (
    id INT AUTO_INCREMENT PRIMARY KEY,
    eng_name VARCHAR(100) NOT NULL UNIQUE,
    scientific_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS animal_translation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    animal_id INT NOT NULL,
    language_code VARCHAR(10) NOT NULL,
    display_name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_animal_language (animal_id, language_code),
    CONSTRAINT fk_translation_animal
        FOREIGN KEY (animal_id) REFERENCES animal_main(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS feedback_photos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_path VARCHAR(500) NOT NULL,
    predicted_class VARCHAR(100),
    user_confirmed_class VARCHAR(100),
    is_approved TINYINT DEFAULT 0 COMMENT '0=pending, 1=approved, -1=rejected/missing',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
