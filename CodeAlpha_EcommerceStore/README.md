# AlphaCart - E-Commerce Platform 🛒
A full-stack, secure, and responsive e-commerce web application built with Django for the CodeAlpha Internship.

## ✨ Features
* **User Authentication:** Secure OTP-based email verification for registration and dual-login system.
* **Shopping Cart & Checkout:** Dynamic cart management with coupon integration and secure checkout.
* **Order Tracking:** Live order status tracking (Processing, Shipped, Delivered) with visual badges.
* **Admin Dashboard:** Graphical analytics (Chart.js), inventory management, and 1-click CRUD operations.
* **Security:** Hidden environment variables, no hardcoded sensitive credentials.

## 🚀 How to Run Locally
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