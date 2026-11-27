"""What each platform can do today. 'verified' means the official page was checked in this build."""
PLATFORMS = [
    {"key": "pinterest", "name": "Pinterest", "status": "manual_now", "verified": True,
     "needs": "Business account. The official Trends API is limited in scope; publishing needs a developer app with OAuth."},
    {"key": "facebook_page", "name": "Facebook Page", "status": "manual_now", "verified": False,
     "needs": "Page admin role. Automatic posting needs app review. Not verified in this build."},
    {"key": "facebook_groups", "name": "Facebook Groups", "status": "not_available_via_api", "verified": False,
     "needs": "Read groups yourself and paste public links. A third-party note says group content API access ended; Meta's page not checked here."},
    {"key": "instagram", "name": "Instagram", "status": "needs_app_review", "verified": True,
     "needs": "Business or Creator account. Hashtag search: at most 30 unique hashtags per 7 days, after App Review. No comments via the API."},
    {"key": "google", "name": "Google search and Trends", "status": "manual_now", "verified": False,
     "needs": "No official Trends API was verified in this build. Use manual exports."},
    {"key": "linkedin", "name": "LinkedIn", "status": "deferred_by_owner", "verified": False, "needs": "Deferred by owner."},
    {"key": "youtube", "name": "YouTube", "status": "deferred_by_owner", "verified": False, "needs": "Deferred by owner."},
    {"key": "tiktok", "name": "TikTok", "status": "deferred_by_owner", "verified": False, "needs": "Deferred by owner."},
]
