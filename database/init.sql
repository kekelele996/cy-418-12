CREATE TABLE IF NOT EXISTS roles (id SERIAL PRIMARY KEY, name VARCHAR(32) UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS user_roles (user_id INT NOT NULL, role_id INT NOT NULL);
CREATE TABLE IF NOT EXISTS operation_logs (id SERIAL PRIMARY KEY, actor_id INT, action VARCHAR(128), detail TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS rules (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(128) UNIQUE NOT NULL,
    clause_type VARCHAR(32) NOT NULL DEFAULT 'other',
    risk_level VARCHAR(32) NOT NULL DEFAULT 'low',
    suggestion TEXT NOT NULL DEFAULT '',
    is_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_rules_keyword ON rules(keyword);
INSERT INTO roles(name) VALUES ('user'), ('lawyer'), ('admin') ON CONFLICT DO NOTHING;
INSERT INTO rules (keyword, clause_type, risk_level, suggestion, is_enabled) VALUES
    ('违约', 'breach', 'high', '建议明确违约责任边界、赔偿限额和举证责任。', TRUE),
    ('赔偿', 'breach', 'high', '建议明确违约责任边界、赔偿限额和举证责任。', TRUE),
    ('知识产权', 'ip', 'medium', '建议明确知识产权归属、使用范围和侵权责任。', TRUE),
    ('著作权', 'ip', 'medium', '建议明确知识产权归属、使用范围和侵权责任。', TRUE),
    ('专利', 'ip', 'medium', '建议明确知识产权归属、使用范围和侵权责任。', TRUE),
    ('保密', 'confidentiality', 'medium', '建议明确保密范围、期限和保密义务例外。', TRUE),
    ('秘密', 'confidentiality', 'medium', '建议明确保密范围、期限和保密义务例外。', TRUE),
    ('仲裁', 'dispute', 'medium', '建议明确争议解决方式、管辖法院和适用法律。', TRUE),
    ('诉讼', 'dispute', 'medium', '建议明确争议解决方式、管辖法院和适用法律。', TRUE),
    ('争议', 'dispute', 'medium', '建议明确争议解决方式、管辖法院和适用法律。', TRUE),
    ('付款', 'payment', 'high', '建议明确付款时间、金额、逾期责任和发票要求。', TRUE),
    ('逾期', 'payment', 'high', '建议明确付款时间、金额、逾期责任和发票要求。', TRUE),
    ('发票', 'payment', 'high', '建议明确付款时间、金额、逾期责任和发票要求。', TRUE),
    ('其他', 'other', 'low', '建议根据实际情况进行人工复核。', TRUE)
ON CONFLICT (keyword) DO NOTHING;

