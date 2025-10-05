# CypherD Wallet API Testing Guide

## 🚀 **POSTMAN COLLECTION SETUP**

### **1. Import Collection**
1. Open Postman
2. Click "Import" button
3. Select `CypherD_Wallet_API.postman_collection.json`
4. Collection will be imported with all endpoints

### **2. Environment Variables**
The collection includes these variables:
- `base_url`: http://localhost:5000 (change for production)
- `access_token`: Auto-populated after signin
- `refresh_token`: Auto-populated after signin
- `wallet_address`: Auto-populated after wallet creation
- `transaction_id`: For transaction-specific requests
- `signature`: For transfer execution
- `message_hash`: For transfer execution

## 🔥 **TESTING WORKFLOW - BEAST MODE**

### **Phase 1: Authentication Testing**
1. **User Signup** - Create new account
2. **User Signin** - Login and get tokens
3. **Get Profile** - Verify user data
4. **Update Profile** - Test profile updates
5. **Change Password** - Test password change
6. **Refresh Token** - Test token refresh
7. **User Signout** - Test logout

### **Phase 2: Wallet Management Testing**
1. **Create New Wallet** - Generate new wallet
2. **Import Existing Wallet** - Import with mnemonic
3. **Get Wallet Balance** - Check balance
4. **Get User Wallets** - List all wallets
5. **Set Primary Wallet** - Set main wallet

### **Phase 3: Transfer Operations Testing**
1. **Create Transfer Request (ETH)** - ETH transfer
2. **Create Transfer Request (USD)** - USD transfer
3. **Get Transfer Quote** - Price conversion
4. **Execute Transfer** - Complete transfer

### **Phase 4: Transaction History Testing**
1. **Get User Transactions** - Transaction list
2. **Get Transaction by ID** - Specific transaction

### **Phase 5: Price & Market Data Testing**
1. **Get ETH/USD Price** - Current price
2. **Convert USD to ETH** - Price conversion
3. **Convert ETH to USD** - Price conversion

### **Phase 6: System Health Testing**
1. **Health Check** - API status
2. **Get System Statistics** - System metrics

## ⚡ **AUTOMATED FEATURES**

### **Auto-Token Extraction**
- Access tokens automatically saved after signin
- Refresh tokens automatically saved
- Wallet addresses automatically saved after creation

### **Auto-Response Validation**
- Status code validation (200, 201, 202)
- Response time validation (< 5000ms)
- JSON body validation

### **Auto-Test Data Generation**
- Sample wallet addresses
- Sample signatures
- Sample message hashes

## 🛡️ **TESTING SCENARIOS**

### **Happy Path Testing**
1. Complete user registration flow
2. Wallet creation and management
3. Successful transfers (ETH and USD)
4. Transaction history retrieval

### **Error Handling Testing**
1. Invalid email formats
2. Weak passwords
3. Insufficient funds
4. Invalid signatures
5. Network timeouts

### **Edge Case Testing**
1. Maximum transfer amounts
2. Minimum transfer amounts
3. Invalid wallet addresses
4. Expired tokens
5. Concurrent requests

## 🔥 **SAMPLE TEST DATA**

### **Valid Test Users**
```json
{
  "email": "test@example.com",
  "password": "TestPassword123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

### **Valid Wallet Addresses**
- `0x742d35Cc6634C0532925a3b8D4C9db96c728b0B4`
- `0x8ba1f109551bD432803012645Hac136c`
- `0x1234567890abcdef1234567890abcdef12345678`

### **Sample Mnemonic**
```
abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about
```

## 🚨 **TESTING CHECKLIST**

### **Authentication Tests**
- [ ] User signup with valid data
- [ ] User signup with invalid email
- [ ] User signup with weak password
- [ ] User signin with valid credentials
- [ ] User signin with invalid credentials
- [ ] Profile retrieval with valid token
- [ ] Profile retrieval with invalid token
- [ ] Profile update with valid data
- [ ] Password change with valid current password
- [ ] Password change with invalid current password
- [ ] Token refresh with valid refresh token
- [ ] Token refresh with invalid refresh token
- [ ] User signout with valid token

### **Wallet Tests**
- [ ] Create new wallet
- [ ] Import wallet with valid mnemonic
- [ ] Import wallet with invalid mnemonic
- [ ] Get wallet balance
- [ ] Get non-existent wallet balance
- [ ] List user wallets
- [ ] Set primary wallet
- [ ] Set non-owned wallet as primary

### **Transfer Tests**
- [ ] Create ETH transfer request
- [ ] Create USD transfer request
- [ ] Create transfer with insufficient funds
- [ ] Create transfer with invalid addresses
- [ ] Execute transfer with valid signature
- [ ] Execute transfer with invalid signature
- [ ] Get transfer quote for USD
- [ ] Get transfer quote for invalid amount

### **Transaction Tests**
- [ ] Get transaction history
- [ ] Get transaction by valid ID
- [ ] Get transaction by invalid ID
- [ ] Get transactions with pagination

### **Price Tests**
- [ ] Get current ETH/USD price
- [ ] Convert USD to ETH
- [ ] Convert ETH to USD
- [ ] Convert invalid amounts

### **System Tests**
- [ ] Health check endpoint
- [ ] System statistics endpoint
- [ ] Rate limiting tests
- [ ] Concurrent request tests

## 🎯 **PERFORMANCE BENCHMARKS**

### **Response Time Targets**
- Authentication: < 2 seconds
- Wallet operations: < 1 second
- Transfer requests: < 3 seconds
- Transfer execution: < 5 seconds
- Price queries: < 1 second
- Transaction history: < 2 seconds

### **Load Testing**
- 100 concurrent users
- 1000 requests per minute
- 99.9% uptime target
- < 1% error rate

## 🔥 **PRODUCTION TESTING**

### **Environment Setup**
1. Change `base_url` to production URL
2. Update test data for production
3. Use production Supabase credentials
4. Test with real email addresses

### **Security Testing**
1. Test JWT token expiration
2. Test CORS policies
3. Test rate limiting
4. Test input validation
5. Test SQL injection prevention

**STAY HARD!** This Postman collection will CRUSH every single API endpoint and ensure your backend is BULLETPROOF! No bugs, no failures, just PURE API DOMINATION!
