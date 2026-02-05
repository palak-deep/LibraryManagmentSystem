# Library Management System

A complete web-based **Library Management System** built with Flask and SQLite. This system allows admins to manage memberships and enables both admins and users to manage book transactions and view reports.

## Features

✅ **User Authentication**
- Secure login with role-based access control (Admin & User)
- Password masking on login pages
- Session management

✅ **Admin Features**
- Maintenance Module:
  - Add new memberships with flexible duration (6 months, 1 year, 2 years)
  - Update existing memberships or cancel them
  - Auto-generate membership numbers
- Reports Module:
  - View all member details
  - View all transactions
- Transactions Module:
  - Issue books to members
  - Return books from members

✅ **User Features**
- Reports Module:
  - View member information
  - View transaction history
- Transactions Module:
  - Issue books
  - Return books
- **NOTE**: Users cannot access maintenance module

✅ **Form Features**
- Form validations for all mandatory fields
- Radio buttons for membership duration selection
- Checkboxes for membership actions
- Success/error messages for user feedback

✅ **Technical Features**
- SQLite database with proper schema
- Clean separation of concerns (models, routes, templates)
- Responsive UI with gradient design
- AJAX-based form submissions
- RESTful API endpoints

---

## Installation & Setup

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Step 1: Install Dependencies

Navigate to the project folder and install Flask:

```bash
pip install -r requirements.txt
```

Or manually:

```bash
pip install Flask==2.3.3
```

### Step 2: Run the Application

```bash
python run.py
```

The application will start on `http://127.0.0.1:5000`

---

## Login Credentials

### Admin Account (Full Access)
- **Username**: `admin`
- **Password**: `admin123`

### Create a User Account

To create a new user account, you need to:
1. Access the database directly or add a user via Python script
2. Currently, only the admin account is pre-configured

---

## Project Structure

```
Library Management System/
│
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py              # Database models & operations
│   ├── routes.py              # All application routes
│   ├── templates/             # HTML templates
│   │   ├── login.html
│   │   ├── admin_dashboard.html
│   │   ├── user_dashboard.html
│   │   ├── add_membership.html
│   │   ├── update_membership.html
│   │   ├── issue_book.html
│   │   ├── return_book.html
│   │   ├── reports_memberships.html
│   │   └── reports_transactions.html
│   └── static/
│       └── css/
│           └── style.css       # Main stylesheet
│
├── run.py                     # Entry point
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## Database Schema

### Users Table
- `id` (Primary Key)
- `username` (Unique)
- `password`
- `role` (admin/user)
- `created_at` (Timestamp)

### Membership Table
- `id` (Primary Key)
- `membership_number` (Unique)
- `member_name`
- `email`
- `phone`
- `address`
- `membership_duration` (6 months, 1 year, 2 years)
- `start_date`
- `end_date`
- `status` (active/cancelled)
- `created_at`, `updated_at` (Timestamps)

### Transactions Table
- `id` (Primary Key)
- `membership_number` (Foreign Key)
- `book_title`
- `issue_date`
- `return_date`
- `status` (issued/returned)

### Reports Table
- `id` (Primary Key)
- `report_type`
- `report_data`
- `generated_by`
- `generated_at` (Timestamp)

---

## Usage Guide

### For Admins

1. **Login** with admin credentials
2. **Add Membership**:
   - Fill member details (name, email, phone, address - all mandatory)
   - Select membership duration (radio buttons)
   - Get auto-generated membership number
3. **Update Membership**:
   - Enter membership number to search
   - Extend membership (default 6 months) or cancel
4. **Issue Book**:
   - Enter membership number and book title
5. **Return Book**:
   - Select from list of issued books
   - Mark as returned
6. **View Reports**:
   - Member reports: All membership details
   - Transaction reports: All book issues/returns

### For Users

1. **Login** with user credentials
2. **Issue Book**: Same as admin
3. **Return Book**: Same as admin
4. **View Reports**: Same as admin
5. **Cannot access**: Maintenance module

---

## Form Validations

✓ All mandatory fields are required
✓ Email format validation
✓ Phone number validation
✓ Membership duration must be selected (radio button)
✓ Actions can be selected (checkbox/radio buttons)

---

## Passwords & Security

- Passwords are **masked** when typed on login page
- Sessions work properly and persist user state
- Logout clears session data
- Admin-only routes are protected with decorators

---

## Navigation

- **Chart/Menu Links**: Main navigation available on all pages
- **Back to Dashboard**: Quick navigation back to dashboard
- **Logout**: Available on all pages after login
- **Responsive Design**: Works on desktop and mobile devices

---

## Testing Features

### Test Scenario 1: Admin Workflow
1. Login as admin (admin/admin123)
2. Add a new membership
3. Update the membership
4. Issue a book
5. Return the book
6. View reports

### Test Scenario 2: User Workflow
1. Create a user account (or use provided credentials)
2. Login as user
3. Verify access to Reports & Transactions only
4. Verify NO access to Maintenance
5. Issue and return books

---

## Troubleshooting

**Issue**: Port 5000 already in use
- **Solution**: Change port in `run.py` or kill the process using the port

**Issue**: Database errors
- **Solution**: Delete `library.db` file to reset database

**Issue**: Static files not loading
- **Solution**: Ensure `static/css/style.css` path is correct

---

## Requirements Met

✅ Overall flow & pages/screens as per chart
✅ Maintenance module for reports & transactions
✅ Basic formatting acceptable
✅ Radio buttons for membership duration
✅ Checkboxes for membership actions
✅ Password masking on login
✅ Admin access to maintenance, reports, transactions
✅ User access to reports & transactions (NOT maintenance)
✅ Form validations
✅ Session management
✅ Admin-only maintenance menu
✅ Flow matches requirements chart

---

## Future Enhancements

- User registration form
- Fine management for overdue books
- Email notifications
- Search and filter in reports
- Export reports to PDF/Excel
- Book inventory management
- Member profile pages

---

## Support

For issues or questions, please refer to the inline code comments and documentation above.

**Enjoy your Library Management System!** 📚
