-- Sample Data for Testing CypherD Wallet
-- Run this AFTER creating the main schema

-- Insert sample users
INSERT INTO user_profiles (supabase_user_id, email, first_name, last_name, country, city) VALUES
('sample-user-1', 'john.doe@example.com', 'John', 'Doe', 'United States', 'New York'),
('sample-user-2', 'jane.smith@example.com', 'Jane', 'Smith', 'Canada', 'Toronto'),
('sample-user-3', 'alice.johnson@example.com', 'Alice', 'Johnson', 'United Kingdom', 'London');

-- Insert sample wallets (with encrypted mnemonics - these are just examples)
INSERT INTO wallets (user_profile_id, address, mnemonic_encrypted, balance, wallet_name, is_primary) VALUES
((SELECT id FROM user_profiles WHERE email = 'john.doe@example.com'), '0x742d35Cc6634C0532925a3b8D4C9db96c728b0B4', 'encrypted_mnemonic_john', 5.25, 'Main Wallet', TRUE),
((SELECT id FROM user_profiles WHERE email = 'jane.smith@example.com'), '0x8ba1f109551bD432803012645Hac136c', 'encrypted_mnemonic_jane', 3.75, 'Primary Wallet', TRUE),
((SELECT id FROM user_profiles WHERE email = 'alice.johnson@example.com'), '0x1234567890abcdef1234567890abcdef12345678', 'encrypted_mnemonic_alice', 7.50, 'Main Wallet', TRUE);

-- Insert sample transactions
INSERT INTO transactions (from_address, to_address, amount, amount_usd, signature, message_hash, status) VALUES
('0x742d35Cc6634C0532925a3b8D4C9db96c728b0B4', '0x8ba1f109551bD432803012645Hac136c', 1.5, 3000.00, 'sample_signature_1', 'sample_hash_1', 'completed'),
('0x8ba1f109551bD432803012645Hac136c', '0x1234567890abcdef1234567890abcdef12345678', 0.75, 1500.00, 'sample_signature_2', 'sample_hash_2', 'completed'),
('0x1234567890abcdef1234567890abcdef12345678', '0x742d35Cc6634C0532925a3b8D4C9db96c728b0B4', 2.0, 4000.00, 'sample_signature_3', 'sample_hash_3', 'pending');

-- Insert sample price cache
INSERT INTO price_cache (pair, price) VALUES
('eth-usd', 2000.00),
('eth-usd', 2015.50),
('eth-usd', 1998.75);

-- Verify sample data
SELECT 'User Profiles' as table_name, COUNT(*) as record_count FROM user_profiles
UNION ALL
SELECT 'Wallets', COUNT(*) FROM wallets
UNION ALL
SELECT 'Transactions', COUNT(*) FROM transactions
UNION ALL
SELECT 'Price Cache', COUNT(*) FROM price_cache;
