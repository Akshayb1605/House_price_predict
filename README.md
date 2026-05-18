# MedChain — Blockchain-based Medical Records System
### VTU 6th Semester CSE Project

---

## 📌 Project Overview

MedChain is a decentralized medical records management system built on blockchain technology. It ensures that patient health records are **tamper-proof**, **patient-controlled**, and **transparently auditable** without relying on any central authority.

---

## 🎯 Objectives

1. Implement a custom blockchain from scratch in Python
2. Store medical records as immutable blocks
3. Provide patients with ownership and access control over their data
4. Demonstrate Proof-of-Work mining and SHA-256 hashing
5. Build a full-stack web interface using Flask

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     MedChain System                     │
├───────────────┬───────────────────┬─────────────────────┤
│   Patient     │      Doctor       │   Blockchain Layer  │
│  Dashboard    │    Dashboard      │                     │
│               │                  │  Block 0 (Genesis)  │
│ - View records│ - Add records     │       ↓             │
│ - Grant access│ - View patients   │  Block 1 (Record)  │
│ - Revoke access│                  │       ↓             │
└───────┬───────┴─────────┬─────────┤  Block 2 (Record)  │
        │                 │         │       ↓             │
        └────────┬────────┘         │  Block N ...        │
                 │                  └─────────────────────┘
            Flask Backend
         (app.py + blockchain.py)
```

---

## 🔧 Technology Stack

| Component | Technology |
|-----------|-----------|
| Blockchain Logic | Python (custom implementation) |
| Web Framework | Flask 3.x |
| Hashing | SHA-256 (hashlib) |
| Frontend | HTML5 + CSS3 (Jinja2 templates) |
| Consensus | Proof of Work (difficulty=2) |
| Storage | In-memory (demo) |

---

## 📁 Project Structure

```
medchain/
├── app.py              # Flask application & routes
├── blockchain.py       # Block & Blockchain classes
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── templates/
    ├── base.html           # Base layout & navigation
    ├── index.html          # Landing page
    ├── login.html          # Login page
    ├── register.html       # Registration page
    ├── patient_dashboard.html  # Patient view
    ├── doctor_dashboard.html   # Doctor view
    ├── add_record.html     # Add medical record form
    ├── view_records.html   # View patient records
    └── explorer.html       # Blockchain explorer
```

---

## ⚙️ How the Blockchain Works

### Block Structure
```python
Block {
    index         : int        # Position in chain
    timestamp     : str        # When the block was created
    data          : dict       # Medical record payload
    previous_hash : str        # Hash of the previous block
    nonce         : int        # Proof-of-Work counter
    hash          : str        # SHA-256 hash of this block
}
```

### Hash Calculation
```
hash = SHA256(index + timestamp + data + previous_hash + nonce)
```

### Proof of Work (Mining)
- Target: hash must begin with `"00"` (difficulty = 2)
- Nonce is incremented until target is met
- Makes it computationally expensive to alter any block

### Chain Validation
- Every block's hash is recalculated and compared
- Every block's `previous_hash` must match the prior block's `hash`
- Any tampering breaks the chain immediately

---

## 🚀 Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

### 3. Open in Browser
```
http://localhost:5000
```

---

## 🔐 Demo Credentials

| Role    | Username | Password |
|---------|----------|----------|
| Patient | patient1 | pass123  |
| Patient | patient2 | pass123  |
| Doctor  | doctor1  | pass123  |

---

## 🌐 Application Routes

| Route | Description |
|-------|-------------|
| `/` | Landing page |
| `/register` | Create account (patient/doctor) |
| `/login` | Login |
| `/patient/dashboard` | Patient home |
| `/patient/grant_access` | Grant doctor access |
| `/patient/revoke_access` | Revoke doctor access |
| `/doctor/dashboard` | Doctor home |
| `/doctor/add_record` | Add a medical record |
| `/doctor/view_records/<id>` | View patient's records |
| `/explorer` | Visual blockchain explorer |
| `/api/chain` | JSON: full chain |
| `/api/validate` | JSON: chain validity |

---

## 🔑 Key Features

1. **Custom Blockchain** — Pure Python Block & Blockchain classes
2. **SHA-256 Hashing** — Every block cryptographically secured
3. **Proof of Work** — Mining before block addition
4. **Chain Validation** — Real-time tamper detection
5. **Access Control** — Patient-controlled permission system
6. **Blockchain Explorer** — Visual block-by-block inspection
7. **REST API** — JSON endpoints for chain data
8. **Role-Based Users** — Separate Patient and Doctor flows

---

## 📊 Use Case Flow

```
1. Patient registers on MedChain
2. Doctor registers on MedChain
3. Patient grants access to their doctor
4. Doctor adds medical record → Block mined → Added to chain
5. Patient views their immutable record history
6. Anyone can inspect the chain via the Explorer
7. Tampering with any block is instantly detected
```

---

## 🎓 Academic Concepts Demonstrated

- **Cryptographic Hashing** (SHA-256)
- **Linked List Data Structure** (blockchain)
- **Proof-of-Work Consensus**
- **Digital Identity & Access Control**
- **Decentralized Data Management**
- **Web Application Development** (Flask MVC pattern)
- **REST API Design**

---

## 👨‍💻 Future Scope

- Integrate with IPFS for off-chain file storage
- Use Ethereum smart contracts for real decentralization
- Add digital signatures (RSA/ECDSA) for non-repudiation
- Mobile app with QR-based record sharing
- Integration with hospital management systems

---

*Developed for VTU 6th Semester CSE — Blockchain Technology Project*
