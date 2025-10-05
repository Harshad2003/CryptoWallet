-- Additional SQL Scripts for CypherD Wallet
-- Run these after the main schema is created

-- 1. Create a view for user wallet summary
CREATE OR REPLACE VIEW user_wallet_summary AS
SELECT 
    up.id as user_id,
    up.email,
    up.first_name,
    up.last_name,
    COUNT(w.id) as total_wallets,
    SUM(w.balance) as total_balance,
    MAX(w.created_at) as last_wallet_created
FROM user_profiles up
LEFT JOIN wallets w ON up.id = w.user_profile_id
WHERE up.is_active = TRUE
GROUP BY up.id, up.email, up.first_name, up.last_name;

-- 2. Create a view for transaction history with user info
CREATE OR REPLACE VIEW transaction_history AS
SELECT 
    t.id,
    t.from_address,
    t.to_address,
    t.amount,
    t.amount_usd,
    t.status,
    t.created_at,
    sender.email as sender_email,
    receiver.email as receiver_email
FROM transactions t
LEFT JOIN wallets sender_wallet ON t.from_address = sender_wallet.address
LEFT JOIN user_profiles sender ON sender_wallet.user_profile_id = sender.id
LEFT JOIN wallets receiver_wallet ON t.to_address = receiver_wallet.address
LEFT JOIN user_profiles receiver ON receiver_wallet.user_profile_id = receiver.id;

-- 3. Create function to get user's primary wallet
CREATE OR REPLACE FUNCTION get_user_primary_wallet(user_email TEXT)
RETURNS TABLE(
    wallet_id UUID,
    address VARCHAR(42),
    balance NUMERIC(36, 18),
    wallet_name VARCHAR(100)
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        w.id,
        w.address,
        w.balance,
        w.wallet_name
    FROM wallets w
    JOIN user_profiles up ON w.user_profile_id = up.id
    WHERE up.email = user_email 
    AND w.is_primary = TRUE
    AND up.is_active = TRUE;
END;
$$ LANGUAGE plpgsql;

-- 4. Create function to get user's wallet balance
CREATE OR REPLACE FUNCTION get_user_total_balance(user_email TEXT)
RETURNS NUMERIC(36, 18) AS $$
DECLARE
    total_balance NUMERIC(36, 18);
BEGIN
    SELECT COALESCE(SUM(w.balance), 0)
    INTO total_balance
    FROM wallets w
    JOIN user_profiles up ON w.user_profile_id = up.id
    WHERE up.email = user_email 
    AND up.is_active = TRUE;
    
    RETURN total_balance;
END;
$$ LANGUAGE plpgsql;

-- 5. Create function to validate wallet ownership
CREATE OR REPLACE FUNCTION is_wallet_owner(user_email TEXT, wallet_address VARCHAR(42))
RETURNS BOOLEAN AS $$
DECLARE
    is_owner BOOLEAN := FALSE;
BEGIN
    SELECT EXISTS(
        SELECT 1 
        FROM wallets w
        JOIN user_profiles up ON w.user_profile_id = up.id
        WHERE up.email = user_email 
        AND w.address = wallet_address
        AND up.is_active = TRUE
    ) INTO is_owner;
    
    RETURN is_owner;
END;
$$ LANGUAGE plpgsql;

-- 6. Create function to get recent transactions for a user
CREATE OR REPLACE FUNCTION get_user_recent_transactions(user_email TEXT, limit_count INTEGER DEFAULT 10)
RETURNS TABLE(
    transaction_id UUID,
    from_address VARCHAR(42),
    to_address VARCHAR(42),
    amount NUMERIC(36, 18),
    amount_usd NUMERIC(15, 2),
    status VARCHAR(20),
    created_at TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.id,
        t.from_address,
        t.to_address,
        t.amount,
        t.amount_usd,
        t.status,
        t.created_at
    FROM transactions t
    JOIN wallets w ON (t.from_address = w.address OR t.to_address = w.address)
    JOIN user_profiles up ON w.user_profile_id = up.id
    WHERE up.email = user_email 
    AND up.is_active = TRUE
    ORDER BY t.created_at DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;

-- 7. Create function to clean up old price cache entries
CREATE OR REPLACE FUNCTION cleanup_old_price_cache()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM price_cache 
    WHERE timestamp < NOW() - INTERVAL '1 hour';
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- 8. Create indexes for better performance on common queries
CREATE INDEX IF NOT EXISTS idx_wallets_user_primary ON wallets(user_profile_id, is_primary) WHERE is_primary = TRUE;
CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status);
CREATE INDEX IF NOT EXISTS idx_transactions_amount ON transactions(amount);
CREATE INDEX IF NOT EXISTS idx_user_profiles_active ON user_profiles(is_active) WHERE is_active = TRUE;

-- 9. Create a function to get wallet statistics
CREATE OR REPLACE FUNCTION get_wallet_statistics()
RETURNS TABLE(
    total_users INTEGER,
    total_wallets INTEGER,
    total_balance NUMERIC(36, 18),
    total_transactions INTEGER,
    active_users INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        (SELECT COUNT(*)::INTEGER FROM user_profiles WHERE is_active = TRUE) as total_users,
        (SELECT COUNT(*)::INTEGER FROM wallets) as total_wallets,
        (SELECT COALESCE(SUM(balance), 0) FROM wallets) as total_balance,
        (SELECT COUNT(*)::INTEGER FROM transactions) as total_transactions,
        (SELECT COUNT(*)::INTEGER FROM user_profiles WHERE is_active = TRUE AND updated_at > NOW() - INTERVAL '7 days') as active_users;
END;
$$ LANGUAGE plpgsql;

-- 10. Create a function to validate transaction data
CREATE OR REPLACE FUNCTION validate_transaction_data(
    p_from_address VARCHAR(42),
    p_to_address VARCHAR(42),
    p_amount NUMERIC(36, 18)
)
RETURNS BOOLEAN AS $$
DECLARE
    is_valid BOOLEAN := TRUE;
BEGIN
    -- Check if addresses are valid Ethereum addresses
    IF p_from_address !~ '^0x[a-fA-F0-9]{40}$' THEN
        is_valid := FALSE;
    END IF;
    
    IF p_to_address !~ '^0x[a-fA-F0-9]{40}$' THEN
        is_valid := FALSE;
    END IF;
    
    -- Check if amount is positive
    IF p_amount <= 0 THEN
        is_valid := FALSE;
    END IF;
    
    -- Check if sender and recipient are different
    IF p_from_address = p_to_address THEN
        is_valid := FALSE;
    END IF;
    
    RETURN is_valid;
END;
$$ LANGUAGE plpgsql;

-- Verify all functions and views were created
SELECT 
    routine_name, 
    routine_type 
FROM information_schema.routines 
WHERE routine_schema = 'public' 
AND routine_name IN (
    'get_user_primary_wallet',
    'get_user_total_balance', 
    'is_wallet_owner',
    'get_user_recent_transactions',
    'cleanup_old_price_cache',
    'get_wallet_statistics',
    'validate_transaction_data'
)
ORDER BY routine_name;

SELECT 
    table_name 
FROM information_schema.views 
WHERE table_schema = 'public' 
AND table_name IN ('user_wallet_summary', 'transaction_history')
ORDER BY table_name;
