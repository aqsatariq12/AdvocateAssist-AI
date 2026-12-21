"""Shared settings for the Advocate Assistant frontend.

PREVIEW_MODE = True means: the app has NO real login yet (Phase 2).
It lets you look at the client and advocate screens without a database.
In Phase 3 we set it to False and connect real authentication.
"""

PREVIEW_MODE = True

APP_NAME = "Advocate Assistant"
APP_TAGLINE = "AI legal information and advocate referrals for Pakistan"

# Colour palette (also defined as CSS variables in styles/main.css)
NAVY = "#101E32"
DARK_BLUE = "#193C50"
TEAL = "#087E83"
GOLD = "#C7A76C"
BACKGROUND = "#F4F6F8"
TEXT = "#18283C"

# Sidebar menus: (page key, label, material icon)
CLIENT_NAV = [
    ("client_home", "Home", ":material/home:"),
    ("legal_assistant", "Legal Assistant", ":material/forum:"),
    ("case_summary", "Case Summary", ":material/description:"),
    ("my_cases", "My Cases", ":material/folder_open:"),
    ("profile", "Profile", ":material/person:"),
]

ADVOCATE_NAV = [
    ("advocate_home", "Home", ":material/home:"),
    ("advocate_referrals", "Case Referrals", ":material/inbox:"),
    ("advocate_profile", "Profile", ":material/badge:"),
]

ADMIN_NAV = [
    ("admin_home", "Overview", ":material/dashboard:"),
    ("admin_advocates", "Advocate Verification", ":material/verified_user:"),
    ("admin_users", "Users", ":material/group:"),
    ("admin_referrals", "Referrals", ":material/swap_horiz:"),
]

# Pages that are not in the menu but belong under a menu item
PARENT_PAGE = {
    "consent": "case_summary",
    "referral_detail": "advocate_referrals",
}

HOME_PAGE = {"client": "client_home", "advocate": "advocate_home", "admin": "admin_home"}

# The 13 sections produced by case_summary_agent.py (same order and names)
SUMMARY_SECTIONS = [
    ("Case Title", "file"),
    ("Legal Category", "scale"),
    ("Problem Description", "alert"),
    ("Original Incident", "clock"),
    ("Key Facts", "check"),
    ("Parties Involved", "users"),
    ("Date and Location", "pin"),
    ("Evidence Available", "folder"),
    ("Actions Taken So Far", "check"),
    ("User's Concerns", "alert"),
    ("Legal Assistance Requested", "scale"),
    ("Missing Information", "search"),
    ("Questions the Lawyer Should Clarify", "chat"),
]
