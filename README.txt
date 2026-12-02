AI-Based Spam Email Alert System (Streamlit)

1. Python 3.9+ install karein
2. Dataset download: https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
   ZIP extract karke 'spam.csv' is folder mein rakhein
3. pip install -r requirements.txt
4. python train_model.py
5. streamlit run app.py
6. Browser mein khulega: http://localhost:8501

SETUP STEPS:
1. Python 3.10+ install karein (Add to PATH tick karein)
2. Dataset: https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset
   ZIP extract karke spam.csv is folder mein rakhein
   (YA: pip install kagglehub, phir download_data.py run karein)
3. py -m pip install -r requirements.txt
4. py train_model.py
5. py -m streamlit run app.py
6. Browser: http://localhost:8501

FIRST ADMIN USER:
- Pehla user register karein
- Admin banane ke liye SQLite mein: sqlite3 spam_alert.db
  "UPDATE users SET role='admin' WHERE username='apna_username';"

GMAIL INTEGRATION:
- Google Account > Security > 2-Step Verification ON karein
- App Passwords mein naya password generate karein
- Gmail Integration page par email + app password daalein

FEATURES:
Login/Registration, Forgot Password, Dashboard, Detect Spam,
Real-Time Gmail Integration, Phishing Detection, URL Scanner,
Spam Risk Score, Email History (Update/Delete), Blacklist/Whitelist,
Sender Reputation, PDF & CSV Reports, AI Safety Chatbot,
Admin Panel, Model Comparison, Multi-language (EN/HI/GU)