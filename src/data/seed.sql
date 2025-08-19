-- Sample data for Task Manager application
-- This file is for reference only - data is created programmatically

-- Sample Categories
INSERT OR IGNORE INTO categories (name, color) VALUES 
('İş', '#2196F3'),
('Aile', '#4CAF50'),
('Sağlık', '#FF9800'),
('Eğitim', '#9C27B0');

-- Sample Tags
INSERT OR IGNORE INTO tags (name, color) VALUES 
('öncelikli', '#F44336'),
('acil', '#FF5722'),
('kişisel', '#607D8B');

-- Sample Tasks (these are created programmatically in app.py)
-- Task 1: Haftalık raporu hazırla
-- Task 2: Doktor randevusu al  
-- Task 3: Yeni programlama dili öğren
-- Task 4: Aile yemeği organize et
-- Task 5: Proje sunumunu hazırla