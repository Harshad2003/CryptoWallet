-- CypherD Wallet Database Schema
-- Paste this SQL script directly into Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create User Profiles table
CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    supabase_user_id VARCHAR(36) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone_number VARCHAR(20),
    date_of_birth DATE,
    country VARCHAR(100),
    city VARCHAR(100),
    profile_picture_url VARCHAR(500),
    is_verified BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create Wallets table
CREATE TABLE IF NOT EXISTS wallets (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_profile_id UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    address VARCHAR(42) UNIQUE NOT NULL,
    mnemonic_encrypted TEXT NOT NULL,
    balance NUMERIC(36, 18) DEFAULT 0,
    wallet_name VARCHAR(100),
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create Transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    from_address VARCHAR(42) NOT NULL,
    to_address VARCHAR(42) NOT NULL,
    amount NUMERIC(36, 18) NOT NULL,
    amount_usd NUMERIC(15, 2),
    signature TEXT NOT NULL,
    message_hash TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    transaction_hash VARCHAR(66),
    gas_fee NUMERIC(36, 18),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create Price Cache table
CREATE TABLE IF NOT EXISTS price_cache (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    pair VARCHAR(20) NOT NULL,
    price NUMERIC(15, 2) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_user_profiles_supabase_user_id ON user_profiles(supabase_user_id);
CREATE INDEX IF NOT EXISTS idx_user_profiles_email ON user_profiles(email);
CREATE INDEX IF NOT EXISTS idx_wallets_user_profile_id ON wallets(user_profile_id);
CREATE INDEX IF NOT EXISTS idx_wallets_address ON wallets(address);
CREATE INDEX IF NOT EXISTS idx_transactions_from_address ON transactions(from_address);
CREATE INDEX IF NOT EXISTS idx_transactions_to_address ON transactions(to_address);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_price_cache_pair ON price_cache(pair);
CREATE INDEX IF NOT EXISTS idx_price_cache_timestamp ON price_cache(timestamp DESC);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_user_profiles_updated_at 
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_wallets_updated_at 
    BEFORE UPDATE ON wallets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data for testing (optional)
-- Uncomment these lines if you want sample data

-- INSERT INTO user_profiles (supabase_user_id, email, first_name, last_name) VALUES
-- ('sample-user-1', 'test@example.com', 'John', 'Doe'),
-- ('sample-user-2', 'jane@example.com', 'Jane', 'Smith');

-- INSERT INTO wallets (user_profile_id, address, mnemonic_encrypted, balance, wallet_name, is_primary) VALUES
-- ((SELECT id FROM user_profiles WHERE email = 'test@example.com'), '0x742d35Cc6634C0532925a3b8D4C9db96c728b0B4', 'encrypted_mnemonic_here', 5.0, 'Main Wallet', TRUE),
-- ((SELECT id FROM user_profiles WHERE email = 'jane@example.com'), '0x8ba1f109551bD432803012645Hac136c', 'encrypted_mnemonic_here', 3.5, 'Primary Wallet', TRUE);

-- Grant permissions (adjust as needed for your Supabase setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;

-- Verify tables were created
SELECT 
    table_name, 
    table_type 
FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('user_profiles', 'wallets', 'transactions', 'price_cache')
ORDER BY table_name;
