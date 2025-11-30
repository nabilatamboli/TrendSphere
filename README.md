# 🌐 TrendSphere — Personalized News Aggregator  
*A Flask-powered news platform with real-time API integration and a personalized recommendation engine.*

TrendSphere is a modern, responsive web application that aggregates news articles from external APIs and delivers a personalized “For You” feed using user preferences, likes, and category patterns.  
Designed with a clean, Pocket-style UI, TrendSphere offers an engaging and intelligent reading experience.

---

## 🚀 Features

### 🔐 **User Authentication**
- Secure Login & Registration  
- Password hashing using Flask-Bcrypt  
- User sessions handled securely  

### 📰 **News Aggregation**
- Fetches real-time articles from external APIs (NewsAPI/GNews)  
- Stores title, description, image, category, source, and timestamp  
- Category-wise browsing: Tech, Business, Sports, Science, etc.  

### 🤖 **Personalized Recommendation Engine**
- Like-based scoring  
- Category preference learning  
- Lightweight ML-inspired similarity  
- Cold-start recommendations for new users  

### 📊 **Dashboard**
- Personalized For You feed  
- Trending + Latest news  
- Category dropdown filter  
- Save/Unsave articles  
- Responsive grid layout  

### ❤️ **Liked Articles Page**
- Displays all saved articles  
- Improves personalization over time  

### 🖥 **UI/UX**
- Pocket-style article cards  
- Clean, readable typography  
- Custom category dropdown  
- Fully responsive (desktop/tablet/mobile)

---

## 🛠 Tech Stack

### **Frontend**
- HTML, CSS  
- Bootstrap 5  
- Responsive UI components  

### **Backend**
- Python  
- Flask (App Factory Pattern)  
- SQLAlchemy ORM  
- Flask-Session  
- Flask-Bcrypt  

### **APIs**
- NewsAPI / GNews  

### **Database Models**
- User  
- Article  
- UserLikes  
- CategoryPreferences  

---

## 📁 Project Structure

```

TrendSphere/
│── app/
│   ├── auth/
│   ├── dashboard/
│   ├── news/
│   ├── recommender/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── extensions.py
│   └── **init**.py
│── venv/
│── run.py
│── requirements.txt
│── README.md
│── .gitignore

````

---

## 🔧 Installation & Setup

### 1️⃣ Clone the repository  
```bash
git clone https://github.com/YOUR-USERNAME/TrendSphere.git
cd TrendSphere
````

### 2️⃣ Create virtual environment

```bash
python -m venv venv
```

### 3️⃣ Activate environment

**Windows**

```bash
venv\Scripts\activate
```

**Mac/Linux**

```bash
source venv/bin/activate
```

### 4️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 5️⃣ Run the app

```bash
python run.py

## 📌 Future Enhancements

* JWT-based API version
* Dark mode UI
* User-based category weighting with ML
* Infinite scroll
* Multi-language news support

---

## 🙌 Acknowledgment

This project was built as part of my MCA academic work. It helped me deepen my understanding of Flask, backend design, APIs, and personalization logic.


