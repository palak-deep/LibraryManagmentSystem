from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
from .models import User, Membership, Transaction
import string
import random

main_bp = Blueprint('main', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function

def generate_membership_number():
    """Generate unique membership number."""
    return 'LM' + ''.join(random.choices(string.digits, k=8))

@main_bp.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('main.admin_dashboard'))
        else:
            return redirect(url_for('main.user_dashboard'))
    return redirect(url_for('main.login'))

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = User.authenticate(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return jsonify({'success': True, 'role': user['role']})
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'})
    
    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.login'))

@main_bp.route('/dashboard/admin')
@admin_required
def admin_dashboard():
    return render_template('admin_dashboard.html', username=session.get('username'))

@main_bp.route('/dashboard/user')
@login_required
def user_dashboard():
    return render_template('user_dashboard.html', username=session.get('username'))

# ============ MAINTENANCE MODULE (Admin Only) ============

@main_bp.route('/maintenance/add-membership', methods=['GET', 'POST'])
@admin_required
def add_membership():
    if request.method == 'POST':
        data = request.get_json()
        member_name = data.get('member_name')
        email = data.get('email')
        phone = data.get('phone')
        address = data.get('address')
        duration = data.get('duration', '6 months')
        
        # Validation
        if not all([member_name, email, phone, address]):
            return jsonify({'success': False, 'message': 'All fields are mandatory'})
        
        membership_number = generate_membership_number()
        if Membership.create(membership_number, member_name, email, phone, address, duration):
            return jsonify({
                'success': True, 
                'message': 'Membership created successfully',
                'membership_number': membership_number
            })
        else:
            return jsonify({'success': False, 'message': 'Error creating membership'})
    
    return render_template('add_membership.html')

@main_bp.route('/maintenance/update-membership', methods=['GET', 'POST'])
@admin_required
def update_membership():
    if request.method == 'POST':
        data = request.get_json()
        membership_number = data.get('membership_number')
        
        if not membership_number:
            return jsonify({'success': False, 'message': 'Membership number is mandatory'})
        
        member = Membership.get_by_number(membership_number)
        if not member:
            return jsonify({'success': False, 'message': 'Membership not found'})
        
        action = data.get('action', 'extend')
        member_name = data.get('member_name') or member['member_name']
        email = data.get('email') or member['email']
        phone = data.get('phone') or member['phone']
        address = data.get('address') or member['address']
        
        if Membership.update(membership_number, member_name, email, phone, address, action):
            return jsonify({
                'success': True,
                'message': f'Membership {action}ed successfully',
                'member': dict(member)
            })
        else:
            return jsonify({'success': False, 'message': 'Error updating membership'})
    
    return render_template('update_membership.html')

@main_bp.route('/api/membership/<membership_number>')
@admin_required
def get_membership(membership_number):
    member = Membership.get_by_number(membership_number)
    if member:
        return jsonify(dict(member))
    return jsonify({'error': 'Not found'}), 404

# ============ REPORTS MODULE ============

@main_bp.route('/reports/memberships')
@login_required
def reports_memberships():
    members = Membership.get_all()
    return render_template('reports_memberships.html', members=members)

@main_bp.route('/reports/transactions')
@login_required
def reports_transactions():
    transactions = Transaction.get_all()
    return render_template('reports_transactions.html', transactions=transactions)

@main_bp.route('/api/reports/active-members')
@login_required
def api_active_members():
    members = [m for m in Membership.get_all() if m['status'] == 'active']
    return jsonify(members)

# ============ TRANSACTIONS MODULE ============

@main_bp.route('/transactions/issue-book', methods=['GET', 'POST'])
@login_required
def issue_book():
    if request.method == 'POST':
        data = request.get_json()
        membership_number = data.get('membership_number')
        book_title = data.get('book_title')
        
        if not membership_number or not book_title:
            return jsonify({'success': False, 'message': 'All fields are mandatory'})
        
        member = Membership.get_by_number(membership_number)
        if not member:
            return jsonify({'success': False, 'message': 'Member not found'})
        
        if Transaction.create(membership_number, book_title):
            return jsonify({'success': True, 'message': 'Book issued successfully'})
        else:
            return jsonify({'success': False, 'message': 'Error issuing book'})
    
    return render_template('issue_book.html')

@main_bp.route('/transactions/return-book', methods=['GET', 'POST'])
@login_required
def return_book():
    if request.method == 'POST':
        data = request.get_json()
        transaction_id = data.get('transaction_id')
        
        if not transaction_id:
            return jsonify({'success': False, 'message': 'Transaction ID is mandatory'})
        
        if Transaction.return_book(transaction_id):
            return jsonify({'success': True, 'message': 'Book returned successfully'})
        else:
            return jsonify({'success': False, 'message': 'Error returning book'})
    
    transactions = Transaction.get_all()
    issued = [t for t in transactions if t['status'] == 'issued']
    return render_template('return_book.html', transactions=issued)

@main_bp.route('/api/transactions/member/<membership_number>')
@login_required
def get_member_transactions(membership_number):
    trans = Transaction.get_by_membership(membership_number)
    return jsonify(trans)
