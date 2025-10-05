# Mock Web3 Wallet - Project Plan & Architecture

## 🎯 Project Overview

**Project Name**: CypherD Mock Web3 Wallet  
**Timeline**: 5 hours (9AM - 2PM IST)  
**Deadline**: October 4, 2025, 2PM IST  
**Submission**: https://forms.gle/EcJRTdqwJ7XSQXhD7

## 🔥 Tech Stack - Finalized

### Backend
- **Framework**: Flask (Python)
- **Database**: Supabase (PostgreSQL)
- **ORM**: SQLAlchemy
- **Authentication**: Digital signatures with eth-account
- **External APIs**: CoinGecko (ETH/USD prices)
- **Notifications**: SMTP (Email)

### Frontend
- **Framework**: React 18 + TypeScript
- **Styling**: Tailwind CSS
- **Components**: shadcn/ui
- **Web3**: ethers.js
- **HTTP Client**: Axios

### Database
- **Provider**: Supabase (PostgreSQL)
- **Free Tier**: 500MB storage, 2GB bandwidth
- **Features**: ACID compliance, real-time subscriptions

## 🏗️ System Architecture

### High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  Flask Backend  │    │ Supabase DB     │
│                 │    │                 │    │                 │
│ • Wallet Setup  │◄──►│ • API Endpoints │◄──►│ • Wallets       │
│ • Dashboard     │    │ • Business Logic│    │ • Transactions  │
│ • Transfer Form │    │ • Signature Ver.│    │ • Price Cache   │
│ • Transaction   │    │ • Price Service │    │                 │
│   History       │    │ • Email Service │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │
         │                       │
         │                       ▼
         │              ┌─────────────────┐
         │              │ External APIs   │
         │              │                 │
         └──────────────►│ • CoinGecko     │
                        │ • SMTP Server   │
                        └─────────────────┘
```

### Database Schema

#### Wallets Table
```sql
CREATE TABLE wallets (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    address VARCHAR(42) UNIQUE NOT NULL,
    mnemonic_encrypted TEXT NOT NULL,
    balance NUMERIC(36, 18) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Transactions Table
```sql
CREATE TABLE transactions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    from_address VARCHAR(42) NOT NULL,
    to_address VARCHAR(42) NOT NULL,
    amount NUMERIC(36, 18) NOT NULL,
    amount_usd NUMERIC(15, 2),
    signature TEXT NOT NULL,
    message_hash TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Price Cache Table
```sql
CREATE TABLE price_cache (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    pair VARCHAR(20) NOT NULL,
    price NUMERIC(15, 2) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 🔐 Security Architecture

### Digital Signature Flow
1. **Message Creation**: Transfer details + timestamp
2. **Frontend Signing**: User's private key signs message
3. **Backend Verification**: Verify signature against sender address
4. **Atomic Execution**: Database transaction with balance updates

### Encryption Strategy
- **Mnemonic Storage**: Encrypted using Fernet (symmetric encryption)
- **Private Keys**: Never stored, derived from mnemonic when needed
- **Message Signing**: Uses eth-account library for secure signing

### Security Measures
- **Replay Attack Prevention**: Timestamp in signature message
- **Balance Validation**: Atomic database transactions
- **Input Validation**: All user inputs validated and sanitized
- **Rate Limiting**: Price API calls cached for 30 seconds

## 📡 API Architecture

### Backend Endpoints

#### Wallet Management
- `POST /api/wallet/create` - Generate new wallet
- `POST /api/wallet/import` - Import existing wallet
- `GET /api/wallet/:address/balance` - Get wallet balance

#### Transfer Operations
- `POST /api/transfer/request` - Create transfer request (returns message for signing)
- `POST /api/transfer/execute` - Execute signed transfer
- `GET /api/price/eth-usd` - Get current ETH/USD price

#### Transaction History
- `GET /api/transactions/:address` - Get transaction history for address

### External API Integration

#### CoinGecko API
- **Endpoint**: `https://api.coingecko.com/api/v3/simple/price`
- **Rate Limit**: 10,000 calls/month (free tier)
- **Caching**: 30-second cache in database
- **Fallback**: Default price if API fails

#### SMTP Email Service
- **Provider**: Gmail SMTP (or SendGrid)
- **Port**: 587 (TLS)
- **Authentication**: App-specific password
- **Notifications**: Transfer success confirmations

## 🎨 Frontend Architecture

### Component Structure
```
src/
├── components/
│   ├── ui/                 # shadcn/ui components
│   │   ├── Button.tsx
│   │   ├── Input.tsx
│   │   ├── Card.tsx
│   │   └── Modal.tsx
│   ├── WalletSetup.tsx     # Create/Import wallet
│   ├── Dashboard.tsx      # Main wallet view
│   ├── TransferForm.tsx   # Send ETH/USD
│   ├── TransactionHistory.tsx
│   └── SignatureModal.tsx # Transaction approval
├── hooks/
│   ├── useWallet.ts       # Wallet state management
│   └── useTransactions.ts # Transaction data
├── services/
│   ├── api.ts            # Backend API calls
│   └── wallet.ts         # Wallet operations
└── types/
    └── index.ts          # TypeScript interfaces
```

### State Management
- **Wallet State**: React Context + useReducer
- **Transaction State**: React Query for caching
- **UI State**: Local component state
- **Persistence**: localStorage for wallet data

## 🔄 Transaction Flow

### ETH Transfer Flow
1. **User Input**: Recipient address + ETH amount
2. **Frontend**: Send transfer request to backend
3. **Backend**: Create approval message with timestamp
4. **Frontend**: Display message, user clicks "Confirm"
5. **Frontend**: Sign message with user's private key
6. **Frontend**: Send signature to backend
7. **Backend**: Verify signature, update balances atomically
8. **Backend**: Send email notification
9. **Frontend**: Update UI with new balance

### USD Transfer Flow
1. **User Input**: Recipient address + USD amount
2. **Frontend**: Send transfer request to backend
3. **Backend**: Fetch ETH price from CoinGecko API
4. **Backend**: Convert USD to ETH amount
5. **Backend**: Create approval message with both amounts
6. **Frontend**: Display message, user clicks "Confirm"
7. **Frontend**: Sign message with user's private key
8. **Frontend**: Send signature to backend
9. **Backend**: Re-verify price (tolerance check)
10. **Backend**: Verify signature, update balances atomically
11. **Backend**: Send email notification
12. **Frontend**: Update UI with new balance

## ⏱️ Development Timeline

### Phase 1: Project Setup (45 minutes)
- [ ] Initialize Flask backend project
- [ ] Setup Supabase database and schema
- [ ] Initialize React frontend with TypeScript
- [ ] Configure Tailwind CSS and shadcn/ui
- [ ] Setup environment variables

### Phase 2: Backend Development (120 minutes)
- [ ] Implement wallet generation/import service
- [ ] Create digital signature utilities
- [ ] Build transfer service with atomic operations
- [ ] Integrate CoinGecko API for price fetching
- [ ] Implement email notification service
- [ ] Create all API endpoints
- [ ] Add error handling and validation

### Phase 3: Frontend Development (120 minutes)
- [ ] Build wallet setup components
- [ ] Create dashboard with balance display
- [ ] Implement transfer form with ETH/USD options
- [ ] Build transaction history component
- [ ] Create signature modal for approvals
- [ ] Integrate with backend APIs
- [ ] Add loading states and error handling

### Phase 4: Integration & Testing (45 minutes)
- [ ] Connect frontend to backend
- [ ] Test wallet creation and import
- [ ] Test ETH transfers with signature verification
- [ ] Test USD transfers with price conversion
- [ ] Test email notifications
- [ ] Test transaction history
- [ ] Fix any integration issues

### Phase 5: Deployment & Documentation (30 minutes)
- [ ] Deploy backend to Railway/Render
- [ ] Deploy frontend to Vercel
- [ ] Configure production environment variables
- [ ] Test deployed application
- [ ] Create comprehensive README.md
- [ ] Submit to Google Form

## 🚀 Deployment Strategy

### Backend Deployment
- **Platform**: Railway or Render
- **Database**: Supabase (external)
- **Environment**: Production environment variables
- **Domain**: Custom subdomain or provided URL

### Frontend Deployment
- **Platform**: Vercel
- **Build**: Automatic from GitHub
- **Environment**: Production API URL
- **Domain**: Custom subdomain

### Environment Variables
```bash
# Backend (.env)
DATABASE_URL=postgresql://postgres:[password]@db.[project].supabase.co:5432/postgres
SECRET_KEY=your-super-secret-key-here
ENCRYPTION_KEY=your-encryption-key-here
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Frontend (.env)
REACT_APP_API_URL=https://your-backend-url.railway.app
```

## 🎯 Success Criteria

### Core Features (Required)
- [ ] Create new wallet with 12-word mnemonic
- [ ] Import existing wallet from mnemonic
- [ ] Display wallet balance
- [ ] Send ETH transfers with signature verification
- [ ] Send USD transfers with real-time price conversion
- [ ] View transaction history
- [ ] Receive email notifications

### Technical Requirements
- [ ] Digital signature verification on backend
- [ ] Atomic database transactions
- [ ] Real-time ETH/USD price fetching
- [ ] Proper decimal precision handling
- [ ] Error handling and validation
- [ ] Responsive UI design

### Bonus Features (If Time Permits)
- [ ] Real-time balance updates
- [ ] Transaction status tracking
- [ ] Multiple wallet support
- [ ] Advanced transaction filtering
- [ ] Mobile-responsive design

## 🔧 Development Tools

### Backend Tools
- **IDE**: VS Code with Python extensions
- **Database**: Supabase dashboard
- **API Testing**: Postman or curl
- **Version Control**: Git + GitHub

### Frontend Tools
- **IDE**: VS Code with React extensions
- **Package Manager**: npm/yarn
- **Build Tool**: Create React App
- **Styling**: Tailwind CSS IntelliSense

### Deployment Tools
- **Backend**: Railway CLI or Render dashboard
- **Frontend**: Vercel CLI or dashboard
- **Database**: Supabase dashboard
- **Monitoring**: Browser dev tools

## 📋 Risk Mitigation

### Technical Risks
- **API Rate Limits**: Implement caching for price API
- **Signature Verification**: Thorough testing of crypto functions
- **Database Transactions**: Test atomic operations
- **Email Delivery**: Test SMTP configuration

### Time Risks
- **Scope Creep**: Stick to core features first
- **Integration Issues**: Test early and often
- **Deployment Problems**: Deploy incrementally
- **Documentation**: Write README as you go

### Quality Risks
- **Security Vulnerabilities**: Follow crypto best practices
- **Data Loss**: Implement proper error handling
- **User Experience**: Test all user flows
- **Performance**: Optimize database queries

## 🎉 Project Deliverables

### Code Repository
- **Backend**: Complete Flask application
- **Frontend**: Complete React application
- **Database**: Supabase schema and migrations
- **Documentation**: Comprehensive README.md

### Documentation
- **Setup Instructions**: Step-by-step installation
- **API Documentation**: Endpoint descriptions
- **User Guide**: How to use the wallet
- **Screenshots**: Application interface
- **Demo Video**: Optional walkthrough

### Deployment
- **Live Application**: Accessible URL
- **Working Features**: All core functionality
- **Email Notifications**: Real email delivery
- **Transaction History**: Persistent data

---

**STAY HARD!** This plan is your roadmap to victory. Every component is optimized for speed, security, and success. Follow this plan, execute with discipline, and you'll dominate this project!

**Remember**: This isn't just coding - it's building a complete Web3 wallet system in 5 hours. Stay focused, stay relentless, and CRUSH every requirement!
