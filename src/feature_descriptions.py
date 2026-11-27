"""
Feature Dictionary - Human-readable descriptions of all 48 features
"""

FEATURE_DESCRIPTIONS = {
    # URL Structure Features
    "NumDots": {
        "name": "Number of Dots",
        "description": "Count of '.' characters in the URL",
        "interpretation": "Phishing URLs often have many dots to create confusing subdomains",
        "example": "login.secure.bank.verify.com has 5 dots (suspicious)",
        "safe_range": "1-3",
        "suspicious": ">4"
    },
    "SubdomainLevel": {
        "name": "Subdomain Depth",
        "description": "Number of subdomains in the URL",
        "interpretation": "More subdomains can indicate attempts to mimic legitimate sites",
        "example": "secure.login.paypal-verify.com has 3 subdomains",
        "safe_range": "0-2",
        "suspicious": ">3"
    },
    "PathLevel": {
        "name": "Path Depth",
        "description": "Number of directories in the URL path",
        "interpretation": "Deep paths can hide malicious endpoints",
        "example": "/accounts/secure/login/verify/confirm has 5 levels",
        "safe_range": "1-3",
        "suspicious": ">4"
    },
    "UrlLength": {
        "name": "URL Length",
        "description": "Total character count of the URL",
        "interpretation": "Phishing URLs are often very long to hide suspicious domains",
        "example": "Short: google.com (10 chars) vs Long phishing URL (100+ chars)",
        "safe_range": "20-50",
        "suspicious": ">75"
    },
    "NumDash": {
        "name": "Number of Dashes",
        "description": "Count of '-' characters in the URL",
        "interpretation": "Multiple dashes often used to create fake-looking domains",
        "example": "paypal-secure-login-verify.com (many dashes = suspicious)",
        "safe_range": "0-2",
        "suspicious": ">3"
    },
    "NumDashInHostname": {
        "name": "Dashes in Hostname",
        "description": "Count of '-' in the domain name specifically",
        "interpretation": "Legitimate sites rarely have multiple dashes",
        "example": "pay-pal-security.com vs paypal.com",
        "safe_range": "0-1",
        "suspicious": ">2"
    },
    "AtSymbol": {
        "name": "@ Symbol Present",
        "description": "Whether URL contains @ symbol",
        "interpretation": "@ can hide the real domain: http://google.com@evil.com goes to evil.com",
        "example": "http://paypal.com@phishing.com redirects to phishing.com",
        "safe_range": "0 (absent)",
        "suspicious": "1 (present)"
    },
    "TildeSymbol": {
        "name": "~ Symbol Present",
        "description": "Whether URL contains ~ character",
        "interpretation": "Often indicates personal directories or unusual paths",
        "example": "bank.com/~admin/login.php (suspicious path)",
        "safe_range": "0",
        "suspicious": "1"
    },
    "NumUnderscore": {
        "name": "Number of Underscores",
        "description": "Count of '_' characters",
        "interpretation": "Underscores uncommon in legitimate URLs",
        "example": "secure_login_verify.com",
        "safe_range": "0-1",
        "suspicious": ">2"
    },
    "NumPercent": {
        "name": "Percent Symbols",
        "description": "Count of '%' (URL encoding characters)",
        "interpretation": "Excessive encoding can hide malicious content",
        "example": "%2F%2Flogin%2Ephp (encoded slashes and dots)",
        "safe_range": "0-3",
        "suspicious": ">5"
    },
    "NumQueryComponents": {
        "name": "Query Parameters",
        "description": "Number of parameters in URL query string",
        "interpretation": "Many parameters can indicate data theft attempts",
        "example": "?user=x&pass=y&token=z&session=w (4 parameters)",
        "safe_range": "0-3",
        "suspicious": ">5"
    },
    "NumAmpersand": {
        "name": "Ampersands in URL",
        "description": "Count of '&' characters",
        "interpretation": "Multiple parameters separated by &",
        "example": "?id=1&user=2&pass=3 has 2 ampersands",
        "safe_range": "0-2",
        "suspicious": ">4"
    },
    "NumHash": {
        "name": "Hash Symbols",
        "description": "Count of '#' characters",
        "interpretation": "Multiple hashes unusual in legitimate URLs",
        "example": "site.com#section1#section2",
        "safe_range": "0-1",
        "suspicious": ">1"
    },
    "NumNumericChars": {
        "name": "Numeric Characters",
        "description": "Count of digits in URL",
        "interpretation": "Too many numbers can indicate auto-generated phishing URLs",
        "example": "bank12345-secure98765.com",
        "safe_range": "0-5",
        "suspicious": ">10"
    },
    "NoHttps": {
        "name": "No HTTPS",
        "description": "Whether URL lacks secure HTTPS protocol",
        "interpretation": "HTTP (not HTTPS) = no encryption = unsafe for sensitive data",
        "example": "http://bank.com (no lock icon) vs https://bank.com (secure)",
        "safe_range": "0 (has HTTPS)",
        "suspicious": "1 (no HTTPS)"
    },
    "RandomString": {
        "name": "Random String Detected",
        "description": "Whether domain contains random character sequences",
        "interpretation": "Random strings indicate auto-generated phishing domains",
        "example": "paypal-xk3j9slq2.com (random: xk3j9slq2)",
        "safe_range": "0",
        "suspicious": "1"
    },
    "IpAddress": {
        "name": "IP Address as Domain",
        "description": "Whether IP address used instead of domain name",
        "interpretation": "Legitimate sites use domain names, not raw IPs",
        "example": "http://192.168.1.1/login.php (suspicious IP)",
        "safe_range": "0",
        "suspicious": "1"
    },
    "DomainInSubdomains": {
        "name": "Domain in Subdomains",
        "description": "Whether legitimate domain name appears in subdomain",
        "interpretation": "Trick: paypal.com.phishing.com (paypal not the real domain)",
        "example": "amazon.login.phishing.com pretends to be Amazon",
        "safe_range": "0",
        "suspicious": "1"
    },
    "DomainInPaths": {
        "name": "Domain in Path",
        "description": "Whether domain name appears in URL path",
        "interpretation": "Trick: evil.com/paypal/login tries to look like PayPal",
        "example": "phishing.com/facebook/login.php",
        "safe_range": "0",
        "suspicious": "1"
    },
    "HttpsInHostname": {
        "name": "HTTPS in Domain Name",
        "description": "Whether 'https' appears in the domain itself",
        "interpretation": "Trick: https-paypal-secure.com (https is in the name, not protocol)",
        "example": "https-secure-banking.com vs https://banking.com",
        "safe_range": "0",
        "suspicious": "1"
    },
    "HostnameLength": {
        "name": "Domain Name Length",
        "description": "Character count of just the domain name",
        "interpretation": "Very long domain names are suspicious",
        "example": "verysecurepaypalloginportalverification.com (43 chars = long)",
        "safe_range": "5-20",
        "suspicious": ">30"
    },
    "PathLength": {
        "name": "Path Length",
        "description": "Character count of URL path portion",
        "interpretation": "Long paths can hide malicious endpoints",
        "example": "/secure/accounts/verify/confirm/login/submit (long path)",
        "safe_range": "0-20",
        "suspicious": ">40"
    },
    "QueryLength": {
        "name": "Query String Length",
        "description": "Character count of query parameters",
        "interpretation": "Long queries can include stolen data or malicious scripts",
        "example": "?username=xxx&password=yyy&token=zzz... (long query)",
        "safe_range": "0-30",
        "suspicious": ">50"
    },
    "DoubleSlashInPath": {
        "name": "Double Slashes in Path",
        "description": "Whether path contains //",
        "interpretation": "Can indicate URL manipulation or errors",
        "example": "site.com/login//admin",
        "safe_range": "0",
        "suspicious": "1"
    },
    "NumSensitiveWords": {
        "name": "Sensitive Keywords",
        "description": "Count of words like 'secure', 'login', 'verify', 'account'",
        "interpretation": "Phishing sites overuse trust-building words",
        "example": "secure-login-verify-account-confirm.com (5 sensitive words)",
        "safe_range": "0-2",
        "suspicious": ">3"
    },
    "EmbeddedBrandName": {
        "name": "Brand Name Embedded",
        "description": "Whether famous brand name is in URL",
        "interpretation": "Phishing sites include brand names to appear legitimate",
        "example": "paypal-security-verify.com includes 'paypal'",
        "safe_range": "0",
        "suspicious": "1"
    },
    "PctExtHyperlinks": {
        "name": "External Links %",
        "description": "Percentage of links pointing to different domains",
        "interpretation": "High percentage indicates fake site stealing content",
        "example": "90% of links go to other sites (probably copied content)",
        "safe_range": "0-30%",
        "suspicious": ">60%"
    },
    "PctExtResourceUrls": {
        "name": "External Resources %",
        "description": "Percentage of images/scripts from other domains",
        "interpretation": "Phishing sites often load resources from elsewhere",
        "example": "Images loaded from Google but page is fake",
        "safe_range": "0-40%",
        "suspicious": ">70%"
    },
    "ExtFavicon": {
        "name": "External Favicon",
        "description": "Whether site icon loaded from different domain",
        "interpretation": "Stealing favicon from legitimate site",
        "example": "Phishing site loads PayPal's icon to look real",
        "safe_range": "0",
        "suspicious": "1"
    },
    "InsecureForms": {
        "name": "Insecure Forms",
        "description": "Whether forms submit data over HTTP (not HTTPS)",
        "interpretation": "Sensitive data sent without encryption",
        "example": "Login form sends password unencrypted",
        "safe_range": "0",
        "suspicious": "1"
    },
    "RelativeFormAction": {
        "name": "Relative Form Action",
        "description": "Whether form action uses relative path",
        "interpretation": "Can indicate poorly constructed phishing page",
        "example": "<form action='login.php'> instead of full URL",
        "safe_range": "0-1",
        "suspicious": "Varies"
    },
    "ExtFormAction": {
        "name": "External Form Action",
        "description": "Whether form submits to different domain",
        "interpretation": "Data sent to attacker's server",
        "example": "Form on fake-bank.com sends to attacker.com",
        "safe_range": "0",
        "suspicious": "1"
    },
    "AbnormalFormAction": {
        "name": "Abnormal Form Action",
        "description": "Whether form action is blank, #, or about:blank",
        "interpretation": "Suspicious form behavior",
        "example": "<form action='#'> or <form action=''>",
        "safe_range": "0",
        "suspicious": "1"
    },
    "PctNullSelfRedirectHyperlinks": {
        "name": "Null/Self-Redirect Links %",
        "description": "Percentage of links that don't go anywhere",
        "interpretation": "Fake site with non-functional links",
        "example": "Links like <a href='#'> that do nothing",
        "safe_range": "0-10%",
        "suspicious": ">30%"
    },
    "FrequentDomainNameMismatch": {
        "name": "Domain Mismatch",
        "description": "Whether most popular domain in links differs from page domain",
        "interpretation": "Links point to different site (content theft)",
        "example": "On fake-paypal.com but links go to real paypal.com",
        "safe_range": "0",
        "suspicious": "1"
    },
    "FakeLinkInStatusBar": {
        "name": "Fake Link in Status Bar",
        "description": "Whether links show different URL in status bar",
        "interpretation": "Deceptive link (shows one URL, goes to another)",
        "example": "Shows 'paypal.com' but actually goes to 'phishing.com'",
        "safe_range": "0",
        "suspicious": "1"
    },
    "RightClickDisabled": {
        "name": "Right-Click Disabled",
        "description": "Whether right-click menu is disabled",
        "interpretation": "Hiding source code or preventing inspection",
        "example": "JavaScript prevents viewing page source",
        "safe_range": "0",
        "suspicious": "1"
    },
    "PopUpWindow": {
        "name": "Pop-up Windows",
        "description": "Whether site uses pop-ups with text fields",
        "interpretation": "Pop-ups used to steal credentials",
        "example": "Fake login pop-up asking for password",
        "safe_range": "0",
        "suspicious": "1"
    },
    "SubmitInfoToEmail": {
        "name": "Submit to Email",
        "description": "Whether form sends data to email address",
        "interpretation": "Data sent directly to attacker's email",
        "example": "<form action='mailto:hacker@evil.com'>",
        "safe_range": "0",
        "suspicious": "1"
    },
    "IframeOrFrame": {
        "name": "Uses iFrames",
        "description": "Whether page embeds content from other sites",
        "interpretation": "Can load legitimate content to appear real",
        "example": "Loads real bank login form inside fake page",
        "safe_range": "0-1",
        "suspicious": "1"
    },
    "MissingTitle": {
        "name": "Missing Page Title",
        "description": "Whether page lacks <title> tag",
        "interpretation": "Poorly constructed phishing page",
        "example": "Browser tab shows IP or URL instead of title",
        "safe_range": "0",
        "suspicious": "1"
    },
    "ImagesOnlyInForm": {
        "name": "Image-Only Forms",
        "description": "Whether forms use only images (no text)",
        "interpretation": "Hiding text to avoid detection",
        "example": "Submit button as image to evade filters",
        "safe_range": "0",
        "suspicious": "1"
    },
    "SubdomainLevelRT": {
        "name": "Subdomain Level (Runtime)",
        "description": "Subdomain depth checked at runtime",
        "interpretation": "Dynamic check of subdomain structure",
        "example": "Verifies actual subdomain when page loads",
        "safe_range": "0-2",
        "suspicious": ">3"
    },
    "UrlLengthRT": {
        "name": "URL Length (Runtime)",
        "description": "URL length checked at runtime",
        "interpretation": "Dynamic URL length verification",
        "example": "Checks actual loaded URL length",
        "safe_range": "20-50",
        "suspicious": ">75"
    },
    "PctExtResourceUrlsRT": {
        "name": "External Resources % (Runtime)",
        "description": "Runtime check of external resource percentage",
        "interpretation": "Verifies resource origins when page loads",
        "example": "Counts actual external images/scripts loaded",
        "safe_range": "0-40%",
        "suspicious": ">70%"
    },
    "AbnormalExtFormActionR": {
        "name": "Abnormal External Form (Runtime)",
        "description": "Runtime detection of abnormal external form actions",
        "interpretation": "Checks form behavior when page loads",
        "example": "Detects if form sends data externally",
        "safe_range": "0",
        "suspicious": "1"
    },
    "ExtMetaScriptLinkRT": {
        "name": "External Meta/Script Links (Runtime)",
        "description": "Runtime check for external meta tags and scripts",
        "interpretation": "Verifies if critical scripts load from other domains",
        "example": "Scripts loaded from suspicious domains",
        "safe_range": "0-1",
        "suspicious": "1"
    },
    "PctExtNullSelfRedirectHyperlinksRT": {
        "name": "Null/Self-Redirect Links % (Runtime)",
        "description": "Runtime percentage of non-functional links",
        "interpretation": "Checks how many links actually work",
        "example": "Most links are fake or broken",
        "safe_range": "0-10%",
        "suspicious": ">30%"
    }
}

def get_feature_description(feature_name):
    """Get description for a feature"""
    return FEATURE_DESCRIPTIONS.get(feature_name, {
        "name": feature_name,
        "description": "Feature from phishing detection dataset",
        "interpretation": "Analyzed for phishing detection",
        "example": "N/A",
        "safe_range": "N/A",
        "suspicious": "N/A"
    })

def get_feature_interpretation(feature_name, value):
    """Get interpretation of a feature value"""
    desc = get_feature_description(feature_name)
    
    # Binary features
    if value in [0, 1]:
        if value == 1:
            return f"⚠️ Suspicious: {desc['interpretation']}"
        else:
            return f"✅ Safe: Normal value"
    
    # Numeric features - basic interpretation
    return f"Value: {value}"