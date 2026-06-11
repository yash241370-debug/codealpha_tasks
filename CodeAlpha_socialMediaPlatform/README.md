# AlphaSocial Network 🚀
A secure, high-performance, and feature-rich professional social networking application built from scratch using **Django** and **Bootstrap 5**. This project delivers a production-ready MVP with advanced architectures like real-time analytics, automated multi-part email services, and robust privacy management.

---

## 🌟 Elite Feature Matrix

### 1. Gateway & Identity Management (Anti-Spam OTP)
* **Secure Registration:** Multi-step signup process utilizing session caching to securely store user data before identity proof.
* **Passcode Verification:** Generates dynamic 6-digit cryptographic security tokens stored in a dedicated `SocialOTP` layer.
* **Anti-Spam HTML Mailer:** Sends high-priority, branded HTML email layouts equipped with corporate metadata to bypass spam filters and hit the primary inbox directly.

### 2. Instagram-Grade Identity Standards
* **Custom Display Names:** Users can update their public Display Name (`full_name`) anytime via an elegant Bootstrap profile editor modal.
* **Locked Handles:** The account registry name (`@username`) remains a permanent unique identifier to prevent handle spoofing.

### 3. Advanced Account Privacy Controls
* **Private Account Switch:** Users can toggle their profile privacy status (`is_private`) instantly.
* **Secure Timeline Vault:** Restricts non-followers from viewing posts, media, or peer responses on private profiles, presenting a sleek graphical lock screen instead.

### 4. Interactive Live Feed & Networking Engine
* **Universal Search Bar:** Multi-tier search engine parsing usernames and full display names across the database.
* **Asynchronous Notifications:** Real-time drop-down alerts panel tracking peer connections (Follow/Follow-Back actions) and new network stories seamlessly.
* **Media Injection:** Fluid system integration supporting rich text statuses alongside clean media uploads (`post_image`).
* **Engagement Tools:** Collapsible feedback nodes for comments and toggleable asynchronous post likes.

### 5. Enterprise Analytics Dashboard
* **Superuser Command Panel:** A dedicated dashboard restricted strictly to platform admins.
* **Dynamic Visualization:** Uses **Chart.js** to map multi-bar graphs for post interactions (Likes vs. Comments ratios) and doughnut charts for system data footprints (Active Users, Posts, Pending OTPs).

### 6. Cascaded Deletion System (Danger Zone)
* **Wipe Profile Execution:** Allows ordinary users to instantly eliminate their entire system database footprints (cascade deletes posts, follower logs, media, and metadata).
* **Root Protection:** Superusers are completely locked out of self-wiping mechanisms to maintain framework stability.

---

## 🛠️ Tech Stack & Dependencies
* **Core Framework:** Python 3.14+ & Django 6.0.6
* **Database Management:** SQLite3 (Production Relational Structure)
* **UI/UX Layer:** Bootstrap 5, FontAwesome 6, Chart.js (CDN Integrations)
* **Email Engine:** Django SMTP Backend with Multi-part Email Handling

---

## 🚀 Local Deployment Setup

1. Clone the repository: `git clone https://github.com/yourusername/alphacart.git`
2. Create a virtual environment and activate it.
3. Install dependencies: `pip install -r requirements.txt`
4. Create a `.env` file in the root directory and add your credentials:
   ```env
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASS=your_16_digit_app_password
   DJANGO_SECRET_KEY=your_secret_key

---


1. Run migrations: python manage.py migrate

2. Create an admin account: python manage.py createsuperuser

3. Start the server: python manage.py runserver