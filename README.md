# 💳 Money Market Banking App  
*A full-stack online banking simulation built with Python + Flask.*

![Hero Image](static/Hero.jpeg)

---

## 🏦 Overview  
Money Market Banking App is a full-stack web application that simulates real online banking features.  
It includes secure user authentication, checking/savings account management, deposits, withdrawals, transfers, monthly interest calculations, and a dynamic transaction history system — all wrapped in a clean, modern banking UI.

This project demonstrates full-stack skills including backend logic, routing, front-end design, data handling, and session-based authentication.

---

## 🚀 Features

### 🔐 **User Authentication**
- Register new users  
- Secure login using Flask sessions  
- Session-based access protection for dashboard pages  

### 💰 **Account Management**
- Checking & Savings account balances  
- Auto-generated account numbers (CHK / SAV)  
- View balances in real time

### 💵 **Banking Transactions**
- Deposit into any account  
- Withdraw with insufficient-funds protection  
- Transfer between accounts  
- 1% Monthly Savings Interest button  
- Real transaction history log

### 📊 **Transaction History**
- Captures amount, type, date, and account  
- Fully displayed on user dashboard  
- Organized for easy readability

### 🎨 **Modern Banking UI**
- Clean, responsive layout  
- Custom hero image  
- Styled buttons, cards, and forms  
- Consistent Money Market branding

---

## 🛠️ Tech Stack

**Frontend:**  
- HTML  
- CSS  
- Jinja Templates  

**Backend:**  
- Python  
- Flask  

**Tools:**  
- Git & GitHub  
- ngrok (for secure public link)  
- VS Code / PyCharm  

---

## 📂 Project Structure

```
MoneyMarketBankingApp/
│
├── static/
│   └── Hero.jpeg
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── Register.html
│   └── dashboard.html
│
└── app.py
```
