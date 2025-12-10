"""
Step 1: Create the CloudFlow SaaS FAQ Dataset
Run this ONCE to generate faqs.json
Location: backend/scripts/create_faqs.py
"""

import json
from pathlib import Path

FAQS = {
    "product": "CloudFlow - Project Management SaaS",
    "version": "1.0",
    "created_date": "2025-11-21",
    "total_faqs": 30,
    "faqs": [
        # ============ BILLING & SUBSCRIPTIONS (10 FAQs) ============
        {
            "id": 1,
            "category": "Billing",
            "question": "What subscription plans do you offer?",
            "answer": "CloudFlow offers three plans: Starter ($29/month for up to 5 users), Professional ($79/month for up to 20 users), and Enterprise (custom pricing). All plans include core features; Enterprise adds priority support and SSO."
        },
        {
            "id": 2,
            "category": "Billing",
            "question": "How do I upgrade my subscription plan?",
            "answer": "Go to Settings > Billing > Current Plan. Click 'Upgrade', select your new plan, and confirm. The change takes effect immediately. You'll be prorated for the remainder of your billing cycle."
        },
        {
            "id": 3,
            "category": "Billing",
            "question": "Can I downgrade my plan?",
            "answer": "Yes, you can downgrade anytime. Go to Settings > Billing > Current Plan and click 'Downgrade'. The change takes effect at the start of your next billing cycle. If you exceed the user limit, you'll need to remove team members first."
        },
        {
            "id": 4,
            "category": "Billing",
            "question": "What payment methods do you accept?",
            "answer": "We accept all major credit cards (Visa, Mastercard, American Express), PayPal, and bank transfers for annual Enterprise plans."
        },
        {
            "id": 5,
            "category": "Billing",
            "question": "Do you offer a free trial?",
            "answer": "Yes! All new users get a 14-day free trial of the Professional plan. No credit card required to start. After 14 days, you can either subscribe or your account will be archived."
        },
        {
            "id": 6,
            "category": "Billing",
            "question": "How do I cancel my subscription?",
            "answer": "Go to Settings > Billing > Current Plan and click 'Cancel Subscription'. Your access will end at the end of your current billing cycle. You'll receive an email confirmation. Refunds are not available for used subscription time."
        },
        {
            "id": 7,
            "category": "Billing",
            "question": "Can I get a refund if I'm unhappy?",
            "answer": "We offer a 30-day money-back guarantee for annual plans only. If you're unhappy within 30 days of purchase, email support@cloudflow.com with your reason, and we'll process a full refund."
        },
        {
            "id": 8,
            "category": "Billing",
            "question": "Do you offer discounts for annual billing?",
            "answer": "Yes! Pay annually and save 20% compared to monthly billing. You can switch to annual billing in Settings > Billing > Billing Cycle. Annual billing also includes a 30-day money-back guarantee."
        },
        {
            "id": 9,
            "category": "Billing",
            "question": "How do I view my invoices?",
            "answer": "Go to Settings > Billing > Invoices. All your past invoices are listed there with download links. Invoices are also emailed to your account email on each billing date."
        },
        {
            "id": 10,
            "category": "Billing",
            "question": "What happens if my payment fails?",
            "answer": "If a payment fails, you'll receive an email with instructions to update your payment method. You have 3 days to fix it. If not fixed, your subscription will be suspended, but your data is retained for 30 days."
        },
        
        # ============ AUTHENTICATION & ACCOUNT (10 FAQs) ============
        {
            "id": 11,
            "category": "Authentication",
            "question": "How do I create an account?",
            "answer": "Go to CloudFlow.com and click 'Sign Up'. Enter your email and create a password (8+ characters). Verify your email via the link sent to your inbox. You're all set!"
        },
        {
            "id": 12,
            "category": "Authentication",
            "question": "I forgot my password. How do I reset it?",
            "answer": "On the login page, click 'Forgot Password'. Enter your email address and click 'Send Reset Link'. Check your email (including spam folder) for the reset link. Click it and create a new password."
        },
        {
            "id": 13,
            "category": "Authentication",
            "question": "How do I enable two-factor authentication (2FA)?",
            "answer": "Go to Settings > Security > Two-Factor Authentication. Choose SMS or authenticator app. Follow the setup steps and save your backup codes in a safe place. These codes let you access your account if you lose access to your 2FA device."
        },
        {
            "id": 14,
            "category": "Authentication",
            "question": "How do I change my email address?",
            "answer": "Go to Settings > Account > Email. Enter your new email address and click 'Change'. You'll receive a verification email at your new address. Click the link to confirm the change."
        },
        {
            "id": 15,
            "category": "Authentication",
            "question": "Can I delete my account permanently?",
            "answer": "Yes. Go to Settings > Account > Delete Account. Read the warning (all data is permanently deleted). Type your password and confirm. Your account and all data will be deleted within 24 hours."
        },
        {
            "id": 16,
            "category": "Authentication",
            "question": "How do I verify my email address?",
            "answer": "When you sign up, an email is sent to your inbox with a verification link. Click that link to verify. If you don't see it, check your spam folder. You can click 'Resend Verification Email' on the login page."
        },
        {
            "id": 17,
            "category": "Authentication",
            "question": "Can I have multiple accounts?",
            "answer": "No, each email address can only have one CloudFlow account. However, you can invite team members to collaborate in a single workspace. If you need separate workspaces, contact support@cloudflow.com."
        },
        {
            "id": 18,
            "category": "Authentication",
            "question": "What if I'm locked out of my account?",
            "answer": "If you're locked out after multiple failed login attempts, wait 15 minutes before trying again. You can also use 'Forgot Password' to reset access. If you still can't access your account, email support@cloudflow.com with proof of ownership."
        },
        {
            "id": 19,
            "category": "Authentication",
            "question": "How do I invite team members to my workspace?",
            "answer": "Go to Settings > Team > Add Team Member. Enter their email address and select their role (Viewer, Editor, or Admin). They'll receive an invite email. Once they accept, they're added to your workspace."
        },
        {
            "id": 20,
            "category": "Authentication",
            "question": "Can I change my role in a team?",
            "answer": "No, you can't change your own role. The workspace Owner or Admin can change your role. Go to Settings > Team and click your name to modify permissions. Admin roles can manage team members; Editors can't."
        },

        # ============ FEATURES & INTEGRATIONS (10 FAQs) ============
        {
            "id": 21,
            "category": "Features",
            "question": "What are the core features of CloudFlow?",
            "answer": "CloudFlow includes project management, task tracking, team collaboration, file sharing, real-time notifications, and basic reporting. Premium plans add custom workflows, advanced reporting, and integrations."
        },
        {
            "id": 22,
            "category": "Features",
            "question": "Can I export my data?",
            "answer": "Yes! Go to Settings > Data > Export Data. Choose CSV or JSON format. Export includes all projects, tasks, and team info. Exports are emailed to you and available for 7 days."
        },
        {
            "id": 23,
            "category": "Features",
            "question": "How do I integrate CloudFlow with other tools?",
            "answer": "Go to Settings > Integrations. We currently support Slack, Microsoft Teams, Google Drive, Zapier, and GitHub. Click any integration to authorize it. Some integrations require API keys (see documentation)."
        },
        {
            "id": 24,
            "category": "Features",
            "question": "Does CloudFlow have an API?",
            "answer": "Yes, CloudFlow has a REST API for Enterprise plans. Documentation is at api.cloudflow.com. You'll need an API key from Settings > Integrations > API. Rate limits: 1000 requests per hour."
        },
        {
            "id": 25,
            "category": "Features",
            "question": "Can I set user permissions and roles?",
            "answer": "Yes! CloudFlow offers three roles: Viewer (read-only), Editor (can edit tasks), and Admin (can manage team and settings). Assign roles in Settings > Team. Owners always have full access."
        },
        {
            "id": 26,
            "category": "Features",
            "question": "Is there a mobile app?",
            "answer": "CloudFlow web app is fully responsive on mobile. Native iOS and Android apps are coming in Q1 2025. Currently, you can use the web app on any device."
        },
        {
            "id": 27,
            "category": "Features",
            "question": "How do I create custom workflows?",
            "answer": "Custom workflows are available on Professional and Enterprise plans. Go to Settings > Workflows. Create a workflow by setting triggers (when something happens) and actions (what happens next). Professional plan: 5 workflows; Enterprise: unlimited."
        },
        {
            "id": 28,
            "category": "Features",
            "question": "Can I set notifications and alerts?",
            "answer": "Go to Settings > Notifications. You can choose which events trigger alerts (new task, comment, deadline approaching). Choose delivery method: in-app, email, or SMS. SMS requires phone verification."
        },
        {
            "id": 29,
            "category": "Features",
            "question": "Does CloudFlow have SSO (Single Sign-On)?",
            "answer": "Yes, SSO via Google, Microsoft, and Okta is available on Enterprise plans. Contact sales@cloudflow.com to set up. SSO enables centralized identity management and enhances security."
        },
        {
            "id": 30,
            "category": "Features",
            "question": "How do I get support?",
            "answer": "Email support@cloudflow.com (response in 24 hours). Starter plans: email only. Professional+ plans: priority email (2-4 hours) + live chat. Enterprise: dedicated support manager + 24/7 emergency phone line."
        }
    ]
}

def save_faqs():
    """Save FAQs to JSON file"""
    # Create data directory if it doesn't exist
    data_dir = Path("../data")
    data_dir.mkdir(exist_ok=True)
    
    # Save FAQs
    output_path = data_dir / "faqs.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(FAQS, f, indent=2, ensure_ascii=False)
    
    print(f"✅ FAQ dataset created: {output_path}")
    print(f"✅ Total FAQs: {len(FAQS['faqs'])}")
    print("\nCategories:")
    categories = {}
    for faq in FAQS["faqs"]:
        cat = faq["category"]
        categories[cat] = categories.get(cat, 0) + 1
    for cat, count in categories.items():
        print(f"   - {cat}: {count} FAQs")
    
    return output_path

if __name__ == "__main__":
    save_faqs()